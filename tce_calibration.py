"""One-use calibration of the approved VEE-002 body using the normal OP01 transport."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess

from cognitive import ProviderResult
from experimental import matches_schema
from openai_transport import (COST_LIMIT, INPUT_LIMIT, MODEL, MODEL_VERSION, OUTPUT_LIMIT, PROJECT,
                              PROVIDER, OpenAIResponses, provider_id)
from provider import CALIBRATION_SCOPE, Grant, GuardedProvider, digest
from research import Problem, required
import planning

BODY_SHA256 = "ce018c7071c5bff1e06414fc2dc4fcaee2eead98f57f9dca3529fdb0c3b14638"
CYCLE = "f8283e725656483cb3261875ae52ddf6"
ACCOUNT = "osvaldovegaoses-0940-resource"
GROUP = "new"
REFERENCE_ESTIMATE = 57_200
REFERENCE = "https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gpt-6-2-astra-and-gpt-6-2-sol-now-generally-available-in-microsoft-foundry/4574122"
DEPLOYMENT = dict(account=ACCOUNT, group=GROUP, region="eastus", deployment=MODEL, model=MODEL,
                  version=MODEL_VERSION, sku="DataZoneStandard", capacity=10, state="Succeeded",
                  responses="true", spillover=None)


def utc_now():
    return datetime.now(timezone.utc)


def azure_deployment():
    az = shutil.which("az")
    if not az:
        raise ValueError("Azure CLI no está disponible.")

    def read(*args):
        completed = subprocess.run([az, "cognitiveservices", "account", *args,
                                    "--resource-group", GROUP, "--name", ACCOUNT,
                                    "--only-show-errors", "-o", "json"], capture_output=True,
                                   timeout=25, check=True)
        return json.loads(completed.stdout)

    account = read("show", "--query", "{account:name,region:location}")
    fields = ("{deployment:name,model:properties.model.name,version:properties.model.version,"
              "sku:sku.name,capacity:sku.capacity,state:properties.provisioningState,"
              "responses:properties.capabilities.responses,upgrade:properties.versionUpgradeOption,"
              "spillover:properties.spilloverDeploymentName,etag:etag,modified:systemData.lastModifiedAt,"
              "limits:properties.rateLimits[].{kind:key,count:count,seconds:renewalPeriod}}")
    return dict(account, **read("deployment", "show", "--deployment-name", MODEL, "--query", fields), group=GROUP)


def code_revision():
    root = Path(__file__).resolve().parent
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, timeout=5, check=True)
    modules = ("tce_calibration.py", "openai_transport.py", "provider.py", "cognitive.py", "orchestrator.py",
               "adaptive.py", "server.py")
    return dict(commit=revision.stdout.decode("ascii").strip(),
                effective_files_sha256={name: digest((root / name).read_bytes()) for name in modules})


def observe_deployment(reader):
    try:
        settings = reader()
        matched = all(settings.get(key) == value for key, value in DEPLOYMENT.items())
    except (subprocess.SubprocessError, OSError, ValueError, TypeError, AttributeError):
        return dict(checked_at=utc_now().isoformat(), settings=None, matches=False, error="arm_read_unavailable")
    return dict(checked_at=utc_now().isoformat(), settings=settings, matches=matched,
                error=None if matched else "arm_configuration_mismatch")


def public_reference_micros(counts):
    # USD 2.20 input and USD 11.00 output per million. Reasoning is already in output.
    return (22 * counts["input_tokens"] + 110 * counts["output_tokens"] + 9) // 10


def observable_messages(data):
    items = data.get("output")
    if not isinstance(items, list):
        return []
    result = []
    for item in items:
        if not isinstance(item, dict) or item.get("type") != "message" or item.get("role") != "assistant":
            continue
        content = item.get("content")
        if not isinstance(content, list):
            continue
        visible = []
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "output_text" and isinstance(part.get("text"), str):
                visible.append(dict(type="output_text", text=part["text"]))
            elif part.get("type") == "refusal" and isinstance(part.get("refusal"), str):
                visible.append(dict(type="refusal", refusal=part["refusal"]))
        result.append(dict(id=provider_id(item.get("id")), status=provider_id(item.get("status")), content=visible))
    return result


class CalibrationResponses(OpenAIResponses):
    execution_scope = CALIBRATION_SCOPE
    capture_http_errors = True
    reservation_margin = 120

    def __init__(self, approval, revision, *, read_deployment=azure_deployment, open_request=None):
        super().__init__(open_request=open_request)
        self.approval = dict(approval)
        self.revision = revision
        self.read_deployment = read_deployment

    def count_input(self, body):
        return None

    def cost_micros(self, input_tokens, output_tokens):
        # The contractual rate is unknown. Reference cost is recorded separately.
        return None

    def authorize_calibration(self, grant, request, body):
        binding = request.get("calibration")
        if (binding != dict(cycle=CYCLE, plan_version=self.approval["plan_version"])
                or self.approval["scope"] != CALIBRATION_SCOPE
                or self.approval["accepts_residual_risk"] is not True
                or digest(body) != BODY_SHA256 or grant.context_digest != BODY_SHA256
                or (grant.project, grant.operation, grant.model, grant.provider) != (PROJECT, "OP01", MODEL, PROVIDER)
                or grant.experiment is not None
                or (grant.max_cost_micros, grant.max_input_tokens, grant.max_output_tokens, grant.currency)
                != (COST_LIMIT, INPUT_LIMIT, OUTPUT_LIMIT, "USD")):
            raise Problem("TCE-CAL-001 exige el ciclo, el permiso y el cuerpo congelados.", 403)
        approved_at = datetime.fromisoformat(self.approval["approved_at"])
        expires = datetime.fromisoformat(grant.expires)
        if (approved_at.tzinfo is None or not approved_at <= utc_now() < expires
                or expires - approved_at > timedelta(hours=24)):
            raise Problem("La aprobación excepcional está fuera de vigencia.", 403)
        return dict(self.approval, request_bytes_utf8=len(body), preflight_input_tokens=None,
                    contractual_rate=None, nominal_reservation_micros=COST_LIMIT,
                    public_reference=dict(currency="USD", input_per_million="2.20", output_per_million="11.00",
                                          estimate_micros=REFERENCE_ESTIMATE, source=REFERENCE),
                    code=self.revision)

    def submit(self, body, approval, *, idempotency_key, timeout):
        before = observe_deployment(self.read_deployment)
        expired = utc_now() >= datetime.fromisoformat(approval["expires"])
        if (not before["matches"] or expired or not approval.get("calibration")
                or digest(body) != BODY_SHA256 or not os.environ.get("OPENAI_API_KEY")):
            reason = before["error"] or ("grant_expired" if expired else "local_configuration_or_digest_invalid")
            return ProviderResult({}, response=dict(state="local_rejected", reason=reason),
                                  observation=dict(deployment_before=before, deployment_after=None, sent_at=None))
        result = super().submit(body, approval, idempotency_key=idempotency_key, timeout=timeout)
        after = observe_deployment(self.read_deployment)
        response = dict(result.response)
        model = response.get("model")
        unchanged = after["matches"] and before["settings"] == after["settings"]
        observed_version = (MODEL_VERSION if model == f"{MODEL}-{MODEL_VERSION}"
                            else model[len(MODEL) + 1:] if model and model.startswith(MODEL + "-") else None)
        version_evidence = ("direct" if observed_version == MODEL_VERSION
                            else "indirect" if model == MODEL and unchanged and response.get("request_id")
                            else "indeterminate")
        if response.get("usage_verified"):
            response["reference_cost_micros"] = public_reference_micros(result.usage)
        if response.get("state") == "invalid_response" and response.get("status") == "completed":
            response["state"] = "invalid_output"
        if response.get("state") == "structured_output":
            schema = json.loads(body)["text"]["format"]["schema"]
            response["output_schema_valid"] = matches_schema(result.output, schema, schema["$defs"])
            if not response["output_schema_valid"]:
                response["state"] = "invalid_output"
            elif not unchanged or version_evidence == "indeterminate":
                response["state"] = "deployment_verification_incomplete"
        return replace(result, response=response, observation=dict(
            result.observation, deployment_before=before, deployment_after=after,
            deployment_unchanged=unchanged, returned_model=model, returned_version=observed_version,
            version_evidence=version_evidence))

    def observe_response(self, result, *, http_status, raw, data, latency_ms, sent_at):
        data = data if isinstance(data, dict) else {}
        error = data.get("error")
        error = error if isinstance(error, dict) else {}
        incomplete = data.get("incomplete_details")
        key = os.environ.get("OPENAI_API_KEY")
        error_message = error.get("message")
        if isinstance(error_message, str):
            error_message = error_message.replace(key, "[credencial omitida]") if key else error_message
            error_message = error_message[:2048]
        else:
            error_message = None
        received = dict(http_status=http_status, sent_at=sent_at, received_at=utc_now().isoformat(),
                        latency_ms=latency_ms, response_bytes_sampled=len(raw) if raw is not None else None,
                        response_sha256=digest(raw) if raw is not None and len(raw) <= self.max_response_bytes else None,
                        error_code=provider_id(error.get("code")), error_type=provider_id(error.get("type")),
                        error_parameter=provider_id(error.get("param")), error_message=error_message,
                        incomplete_reason=provider_id(incomplete.get("reason")) if isinstance(incomplete, dict) else None,
                        status=provider_id(data.get("status")), model=provider_id(data.get("model")),
                        provider_usage=data.get("usage") if isinstance(data.get("usage"), dict) else None,
                        messages=observable_messages(data))
        # Keep only observable assistant content. No reasoning items or request headers enter the ledger.
        if key:
            for message in received["messages"]:
                for part in message["content"]:
                    field = "text" if part["type"] == "output_text" else "refusal"
                    part[field] = part[field].replace(key, "[credencial omitida]")
        if result.output and key and key in json.dumps(result.output, ensure_ascii=False):
            result = replace(result, output={}, response=dict(result.response, state="invalid_output"))
        return replace(result, observation=received)


def load_calibration(path):
    try:
        config = json.loads(Path(path).read_bytes())
        approval = config["approval"]
        if set(config) != {"approval", "grant"} or set(approval) != {
            "scope", "approved_at", "approval_reference", "accepts_residual_risk", "plan_version"
        }:
            raise ValueError
        grant = Grant(**config["grant"])
        required(approval["approval_reference"])
        if type(approval["plan_version"]) is not int or approval["plan_version"] < 1:
            raise ValueError
        if grant.context_digest != BODY_SHA256:
            raise ValueError
        datetime.fromisoformat(grant.expires)
        datetime.fromisoformat(approval["approved_at"])
        return GuardedProvider(PROVIDER, MODEL, CalibrationResponses(approval, code_revision()), [grant])
    except (ValueError, OSError, TypeError, KeyError, Problem, subprocess.SubprocessError):
        raise ValueError("Configuración local de TCE-CAL-001 inválida o incompleta.") from None


def queue_observation(research, orchestrator, actor, grant_id):
    """Append the approved budget and plan to the v6 working copy, then queue OP01."""
    reason = "Autorización excepcional de una única calibración TCE-CAL-001."
    with research.transaction() as db:
        research.access(db, PROJECT, actor, "govern")
        cycle = research.get(db, "cycles", PROJECT, CYCLE)
        if cycle["version"] != 6 or cycle["state"] != "awaiting_analysis" or cycle.get("history"):
            raise Problem("La preparación requiere la copia intacta de VEE-002 v6.", 409)
        plan = cycle["plan"]
        if plan["version"] != 2 or not planning.fresh(research, db, PROJECT, plan):
            raise Problem("El plan de referencia ya no coincide con el estado evaluado.", 409)
        charter = research.latest(db, "charters", PROJECT)[-1]
        if charter["version"] != 1 or charter["policy"].get("real_budget"):
            raise Problem("La constitución de referencia ya no coincide con la calibración.", 409)
        updated_charter = orchestrator.adaptive.charter(db, PROJECT, actor, dict(
            charter, reason=reason, policy=dict(charter["policy"], real_budget=dict(
                currency="USD", project_micros=COST_LIMIT, cycle_micros=COST_LIMIT))))
        new_plan = planning.build(research, db, PROJECT, plan["candidates"], updated_charter["policy"],
                                  plan, dict(reason=reason, dependencies=plan["dependencies"]))
        prepared = research.put(db, "cycles", PROJECT, actor, dict(
            cycle, snapshot=dict(cycle["snapshot"], charter=updated_charter["version"]), plan=new_plan,
            reason=reason), CYCLE, cycle["version"] + 1)
        return orchestrator.adaptive.queue_cognitive(db, PROJECT, actor, CYCLE, dict(
            version=prepared["version"], operation="OP01", mode="real", grant=grant_id, reason=reason), orchestrator)


def observation_record(task, result, error, authorization_current):
    reservation = task["reservation"]
    response = (task.get("metering") or {}).get("response") or {}
    observation = getattr(result, "observation", None)
    if error == "lease_expired" or response.get("state") == "uncertain_delivery" or result is None:
        classification = "uncertain_delivery"
    elif response.get("state") == "local_rejected" or (observation or {}).get("http_status") in (400, 401, 403, 404, 429):
        classification = "request_rejected"
    elif error == "invalid_output":
        classification = "external_output_invalid"
    elif error:
        classification = "incompatible_response"
    else:
        classification = "valid_cognitive_output"
    return dict(schema_version=1, reserved_run_id=reservation["run_id"],
                execution_origin=("local_preflight" if response.get("state") == "local_rejected"
                                  else reservation["execution_origin"]), classification=classification,
                provider_delivery_established=bool((observation or {}).get("http_status")
                                                   or response.get("request_id")),
                validation=dict(current_authorization=authorization_current,
                                exact_digest=reservation["external"]["digest"],
                                provider_response=response, analytical_error=error),
                observation=observation, metering=task.get("metering"),
                analytical_output=getattr(result, "output", None) or None,
                reconciled_cost_micros=None)
