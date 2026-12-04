"""A provider-neutral transport with a local, one-use authorization boundary."""
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
from hashlib import sha256
from math import isfinite

from research import Problem


def payload(request, context):
    fields = ("operation", "operation_version", "objective", "framework", "restrictions")
    permitted = {field: request[field] for field in fields}
    records = [dict(id=item["ref"]["id"], version=item["ref"]["version"], text=item["text"]) for item in context]
    return json.dumps(dict(permitted, records=records, tools=[], contract_version=2),
                      ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(body):
    return sha256(body).hexdigest()


@dataclass(frozen=True)
class Grant:
    id: str
    project: str
    owner: str
    provider: str
    model: str
    operation: str
    context_digest: str
    currency: str
    max_cost_micros: int
    max_input_tokens: int
    max_output_tokens: int
    expires: str
    charter_version: int | None = None


class GuardedProvider:
    """Transport supplies local token counting, quotes, and a bounded call.

    The application configures this adapter outside the HTTP interface. The
    transport must enforce the supplied limits and never retry a submission.
    """

    mode = "real"

    def __init__(self, provider, model, transport, grants):
        self.provider = provider
        self.model = model
        self.transport = transport
        self.grants = {grant.id: grant for grant in grants}

    def authorize(self, request, context, ident):
        grant = self.grants.get(ident)
        if not grant or (grant.project, grant.owner, grant.provider, grant.model, grant.operation, grant.charter_version) != (
            request["project"], request["authorized_by"], self.provider, self.model, request["operation"],
            request.get("charter_version")
        ):
            raise Problem("Se requiere una autorización externa exacta para esta ejecución.", 403)
        expires = datetime.fromisoformat(grant.expires)
        limits = (grant.max_cost_micros, grant.max_input_tokens, grant.max_output_tokens)
        if (expires.tzinfo is None or expires <= datetime.now(timezone.utc)
                or not isinstance(grant.currency, str) or len(grant.currency) != 3 or not grant.currency.isascii()
                or not grant.currency.isupper() or not grant.currency.isalpha()
                or any(type(value) is not int or value < 1 for value in limits)):
            raise Problem("La autorización externa venció o sus límites son inválidos.", 403)
        body = payload(request, context)
        if grant.context_digest != digest(body):
            raise Problem("El contexto efectivo difiere del autorizado.", 403)
        tokens = self.transport.count_input(body)
        if type(tokens) is not int or not 0 < tokens <= grant.max_input_tokens:
            raise Problem("El contexto excede el límite de entrada autorizado.", 409)
        ceiling = self.transport.quote_micros(grant.max_input_tokens, grant.max_output_tokens, grant.currency)
        if type(ceiling) is not int or not 0 <= ceiling <= grant.max_cost_micros:
            raise Problem("El costo máximo del transporte excede la autorización.", 409)
        return dict(id=grant.id, provider=grant.provider, model=grant.model, owner=grant.owner, expires=grant.expires,
                    digest=grant.context_digest, currency=grant.currency, ceiling_micros=ceiling,
                    input_tokens=tokens, max_input_tokens=grant.max_input_tokens, max_output_tokens=grant.max_output_tokens)

    def execute_authorized(self, request, context, authorization, run_id):
        current = self.authorize(request, context, authorization["id"])
        if current != authorization:
            raise Problem("Cambió la autorización de la ejecución reservada.", 409)
        return self.transport.submit(payload(request, context), current, idempotency_key=run_id, timeout=30)


def receipt(result, authorization):
    usage = getattr(result, "usage", None)
    cost = getattr(result, "cost", None)
    counts = ("input_tokens", "output_tokens")
    valid_usage = (isinstance(usage, dict) and all(type(usage.get(key)) is int and usage[key] >= 0 for key in counts)
                   and not (set(usage) - {*counts, "total_tokens"})
                   and ("total_tokens" not in usage or (type(usage["total_tokens"]) is int
                        and usage["total_tokens"] == sum(usage[key] for key in counts))))
    valid_cost = type(cost) in {int, float} and (type(cost) is int or isfinite(cost)) and cost >= 0
    charged = int((Decimal(str(cost)) * 1_000_000).to_integral_value(rounding=ROUND_CEILING)) if valid_cost else None
    accepted = bool(valid_usage and valid_cost and charged <= authorization["ceiling_micros"]
                    and usage["input_tokens"] <= authorization["max_input_tokens"]
                    and usage["output_tokens"] <= authorization["max_output_tokens"])
    return dict(accepted=accepted, usage=usage if valid_usage else None, cost_micros=charged,
                currency=authorization["currency"])
