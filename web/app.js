"use strict";

const byId = id => document.getElementById(id);
let token, active, state;
let tab = "Escritorio";

const tabs = ["Escritorio", "Cuaderno", "Fuentes", "Preguntas e hipótesis", "Objetos",
  "Avances propuestos", "Evidencia y validez", "Complejidad", "Triangulación", "Operaciones", "Historial", "Orquestador", "Revisión humana"];
const kinds = {question:"Pregunta", line:"Línea", reflection:"Reflexión", source:"Fuente",
  fragment:"Fragmento", hypothesis:"Hipótesis", concept:"Concepto", observation:"Observación",
  memo:"Memo", claim:"Afirmación", controversy:"Controversia"};
const review = {proposed:["accept","reject","reformulate","ground","contrast","review"],
  grounded:["contrast","review"], contrasted:["review"], in_review:["accept","reject","reformulate"],
  reformulation:["resubmit"], incorporated:["supersede"]};
const actions = {accept:"Incorporar", reject:"Rechazar", reformulate:"Pedir reformulación",
  approve:"Autorizar contraste", abstain:"Declarar no pertinente", complete:"Registrar resultados",
  start:"Iniciar",
  revise:"Solicitar revisión",
  ground:"Fundamentar", contrast:"Contrastar", review:"Abrir revisión", resubmit:"Volver a proponer",
  supersede:"Marcar como superado"};
const states = {proposed:"Propuesto", grounded:"Fundamentado", contrasted:"Contrastado", in_review:"En revisión",
  reformulation:"En reformulación", incorporated:"Incorporado", rejected:"Rechazado", superseded:"Superado"};

function element(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}

function button(text, fn) {
  const node = element("button", text);
  node.type = "button";
  node.onclick = () => perform(fn);
  return node;
}

async function perform(fn) {
  byId("message").textContent = "";
  try { await fn(); } catch (error) { byId("message").textContent = error.message; }
}

async function api(path = "", data) {
  const res = await fetch("/api/projects" + path, {
    method: data === undefined ? "GET" : "POST",
    headers: {Authorization: "Bearer " + token, "Content-Type": "application/json"},
    body: data === undefined ? undefined : JSON.stringify(data)
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error);
  return json;
}

async function open(id) {
  const next = await api("/" + id);
  active = id;
  state = next;
  byId("project").hidden = false;
  byId("title").textContent = state.project.title;
  byId("subtitle").textContent = state.project.subtitle;
  render();
}

async function update(path, values) {
  const project = active;
  return api("/" + project + "/" + path, values);
}

async function save(path, values) {
  const project = active;
  await update(path, values);
  if (active === project) await open(project);
}

async function list() {
  const projects = await api();
  byId("projects").replaceChildren(...projects.map(project => button(project.title, async () => {
    tab = "Escritorio";
    await open(project.id);
  })));
  byId("workspace").hidden = false;
}

byId("login").onsubmit = event => {
  event.preventDefault();
  perform(async () => {
    token = new FormData(event.target).get("token");
    await list();
    event.target.reset();
    event.target.hidden = true;
  });
};
byId("new-project").onsubmit = event => {
  event.preventDefault();
  perform(async () => {
    const project = await api("", Object.fromEntries(new FormData(event.target)));
    event.target.reset();
    await list();
    tab = "Escritorio";
    await open(project.id);
  });
};

function latest(rows) {
  return [...new Map(rows.map(row => [row.id, row])).values()];
}

const lines = text => text.split("\n").map(line => line.trim()).filter(Boolean);
const labels = entries => Object.fromEntries(entries);
const levels = labels([["","Sin clasificar"],["event","Acontecimiento"],["experience","Experiencia situada"],
  ["actor_interpretation","Interpretación del actor"],["research_record","Registro investigativo"],
  ["analytical_interpretation","Interpretación analítica"],["theoretical_construction","Construcción teórica"],
  ["scientific_claim","Afirmación científica"],["normative_judgment","Juicio normativo"]]);
const natures = labels([["observational","Observacional"],["testimonial","Testimonial"],["discursive","Discursiva"],
  ["documentary","Documental"],["statistical","Estadística"],["material_territorial","Material y territorial"],
  ["bibliographic","Bibliográfica"],["theoretical_argumentative","Teórica y argumentativa"]]);
const dimensions = labels([["descriptive","Descriptiva"],["interpretive","Interpretativa"],
  ["theoretical","Teórica"],["generalization","Generalización"],["normative","Normativa"],["causal","Causal"]]);
const modalities = labels([["TR01","Datos"],["TR02","Investigadores"],["TR03","Teórica"],["TR04","Metodológica"]]);
const results = labels([["convergence","Convergencia"],["complementarity","Complementariedad"],
  ["divergence","Divergencia"],["contextual_specificity","Especificidad contextual"],
  ["conceptual_emergence","Emergencia conceptual"],["indeterminacy","Indeterminación"],
  ["incommensurability","Inconmensurabilidad"]]);

function multiple(choices) {
  return {multiple: choices};
}

function field(form, name, label, choices, required = true) {
  const wrapper = element("label", label);
  const input = element(choices ? "select" : "textarea");
  input.name = name;
  input.required = required;
  input.multiple = Boolean(choices?.multiple);
  for (const [value, title] of Object.entries(choices?.multiple || choices || {})) {
    const option = element("option", title);
    option.value = value;
    input.append(option);
  }
  wrapper.append(input);
  form.append(wrapper);
  return input;
}

function form(parent, fields, label, submit) {
  const node = element("form");
  for (const args of fields) field(node, ...args);
  node.append(element("button", label));
  node.onsubmit = event => {
    event.preventDefault();
    const values = new FormData(node);
    const data = Object.fromEntries(values);
    for (const select of node.querySelectorAll("select[multiple]")) data[select.name] = values.getAll(select.name);
    perform(() => submit(data));
  };
  parent.append(node);
}

function card(parent, title, detail) {
  const node = element("section");
  node.className = "card";
  node.append(element("h3", title), element("p", detail));
  parent.append(node);
  return node;
}

function showBibliographicPassages(parent, refs) {
  const objects = new Map(state.objects.map(row => [row.id + ":" + row.version, row]));
  for (const ref of refs.filter(ref => ref.kind === "fragment")) {
    const fragment = objects.get(ref.id + ":" + ref.version);
    if (!fragment) continue;
    const passage = element("details");
    passage.append(element("summary", fragment.text.split("\n", 1)[0]), element("p", fragment.text));
    for (const origin of fragment.refs.filter(item => item.kind === "source")) {
      const source = objects.get(origin.id + ":" + origin.version);
      if (!source) continue;
      const [citation, url] = source.text.split("\n");
      passage.append(element("p", citation));
      if (url && /^https:\/\//i.test(url)) {
        const link = element("a", "Abrir documento consultado");
        link.href = url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        passage.append(link);
      }
    }
    parent.append(passage);
  }
}

function objectChoices(objects) {
  return Object.fromEntries(objects.map(o => [o.id, kinds[o.kind] + " · " + o.text.slice(0, 85)]));
}

function renderBibliography(view) {
  const catalogs = {crossref:"Crossref", openalex:"OpenAlex"};
  if (state.role !== "reviewer") {
    form(view, [["provider","Catálogo",catalogs],
      ["query","Consulta pública"], ["consent","Enviar solo esta consulta al catálogo",{no:"No",yes:"Confirmar"}]],
      "Buscar metadatos", data => save("bibliography/search", {
        provider:data.provider, query:data.query, public_query:data.consent === "yes"
      }));
  }
  for (const search of latest(state.bibliography).reverse()) {
    const detail = card(view, catalogs[search.provider] + " · " + search.query,
      [search.state, search.date, search.mode === "real" ? "Catálogo real" :
        search.mode === "simulation" ? "Simulación" : "Modo sin registrar", search.error].filter(Boolean).join(" · "));
    search.results.forEach((item,index) => {
      const record = card(detail,item.title || "Título no disponible",
        [item.year, item.doi, "Metadatos · lectura pendiente"].filter(Boolean).join(" · "));
      if (search.registrations?.some(entry => entry.index === index)) {
        record.append(element("p", "Ficha registrada"));
      } else if (item.title && state.role !== "reviewer") record.append(button("Registrar ficha",
        () => save("bibliography/register", {search:search.id,index})));
    });
  }
}

function renderDocuments(view, objects) {
  const sources = objects.filter(item => item.kind === "source" && !item.simulation_in_foundation);
  const questions = objectChoices(objects.filter(item => item.kind === "question"));
  if (sources.length && state.role !== "reviewer") {
    form(view, [["source","Fuente del documento",objectChoices(sources)],
      ["level","Contenido incorporado",{abstract:"Resumen",full_text:"Texto completo"}],
      ["text_origin","Autoría del contenido",{unclassified:"Autoría por comprobar",publication:"Texto o resumen publicado",
        researcher_summary:"Resumen elaborado por mí"}],
      ["locator","Localizador del documento"],["rights","Procedencia y base de acceso"],
      ["text","Contenido del documento"]], "Registrar documento", data => save("documents/manual",
      {...data,source:sources.find(item => item.id === data.source)}));
    form(view, [["source","Fuente de la publicación",objectChoices(sources)],
      ["identifier","PMCID de la publicación"],["consent","Enviar el identificador a PubMed Central",{no:"No",yes:"Confirmar"}]],
      "Recuperar texto abierto", data => save("documents/retrieve",
      {source:sources.find(item => item.id === data.source),identifier:data.identifier,public_identifier:data.consent === "yes"}));
  }
  for (const document of state.documents) {
    const authorship = {unclassified:"Autoría por comprobar",publication:"Texto o resumen publicado",
      researcher_summary:"Resumen del investigador"};
    const detail = card(view, document.level === "abstract" ? "Resumen registrado" : "Texto completo registrado",
      [document.title, document.locator, document.origin, authorship[document.text_origin ?? "unclassified"],
        document.text_author, document.rights ?? document.license, "v" + document.version].filter(Boolean).join(" · "));
    const text = element("p");
    detail.append(button("Ver contenido", async () => {
      text.textContent = (await api("/" + active + "/documents/" + document.id + "?version=" + document.version)).text;
    }),text);
    if (state.role !== "reviewer" && document.origin !== "simulation") {
      form(detail, [["locator","Localizador del pasaje"],["excerpt","Pasaje consultado"],
        ["paraphrase","Paráfrasis",null,false],["question","Pregunta relacionada",{"":"Sin pregunta",...questions},false],
        ["consulted","Confirmación de consulta",{no:"Pendiente",yes:"Consultado"}]],
        "Registrar pasaje consultado", data => save("documents/passage", {...data, document:document.id, version:document.version,
          consulted:data.consulted === "yes", subjects:objects.filter(item => item.id === data.question)}));
    }
  }
}

const cognitiveOutcomes = {advance:"Propuesta de avance",no_substantive_change:"Sin transformación sustantiva",
  insufficient_evidence:"Evidencia insuficiente",needs_another_operation:"Requiere otra operación",
  insufficient_categories:"Categorías insuficientes"};

function reviewResult(parent, route, version) {
  form(parent, [["decision","Decisión sobre el resultado",{accept_result:"Aceptar resultado",
    reject_result:"Rechazar resultado",request_follow_up:"Solicitar seguimiento"}],
    ["adequacy","Adecuación al objetivo",{adequate:"Adecuada",limited:"Limitada",insufficient:"Insuficiente"}],
    ["reasons","Fundamento de evaluación"],["followUp","Seguimiento, uno por línea",null,false]],
    "Guardar evaluación", data => save(route,{...data,version,follow_up:lines(data.followUp)}));
}

function renderReview(view) {
  const refText = ref => state.objects.find(item => item.id === ref.id && item.version === ref.version)?.text || ref.id;
  const headings = {cycle:"Ciclo adaptativo",run:"Resultado cognitivo",event:"Propuesta epistemológica",link:"Relación pendiente"};
  for (const item of state.review_queue) {
    const detail = card(view,headings[item.kind],item.rationale);
    for (const ref of item.targets) detail.append(element("p",refText(ref)));
    if (item.consequences) detail.append(element("p",item.consequences));
    if (item.outcome) {
      const result = item.outcome.result || item.outcome;
      detail.append(element("p",[cognitiveOutcomes[result.state] || result.state, result.justification, result.consequences]
        .filter(Boolean).join(" · ")));
    }
    if (item.kind === "cycle") {
      const cycle = latest(state.cycles).find(row => row.id === item.id);
      if (item.outcome && !cycle.history.at(-1).assessment)
        reviewResult(detail,"cycles/" + item.id + "/evaluate",item.version);
      else if (!item.outcome) detail.append(button("Abrir ciclo",() => { tab = "Orquestador"; render(); }));
    }
    if (item.kind === "run") reviewResult(detail,"runs/" + item.id + "/review",item.version);
    if (item.kind === "link") detail.append(button("Abrir relaciones",() => { tab = "Objetos"; render(); }));
    for (const event of item.proposals || []) {
      const eventCard = card(detail,event.title,event.argument);
      eventCard.append(button("Abrir propuestas",() => { tab = "Avances propuestos"; render(); }));
    }
  }
  if (!state.review_queue.length) view.append(element("p","No hay elementos de revisión pendientes."));
}

function renderAdaptive(view, objects) {
  const questions = objects.filter(item => item.kind === "question");
  const origins = objects.filter(item => ["reflection","question","source"].includes(item.kind));
  const charter = latest(state.charters)[0];
  if (charter) card(view, "Constitución vigente", charter.purpose + " · " + charter.policy.level);
  if (state.role === "owner" && questions.length) {
    form(view, [["purpose","Propósito"], ["questions","Preguntas autorizadas",multiple(objectChoices(questions))],
      ["epistemology","Orientación epistemológica"], ["methodology","Método"], ["scope","Alcance"],
      ["ethics","Criterios éticos"], ["review","Condiciones de revisión"], ["reason","Motivo"],
      ["level","Autonomía",{AU0:"Manual",AU1:"Recomendación supervisada"}],
      ["maxTasks","Máximo de tareas cognitivas",{t1:"1",t2:"2",t3:"3",t4:"4",t5:"5",t0:"0"}],
      ["projectTasks","Máximo de tareas cognitivas del proyecto",null,false],
      ["operations","Operaciones cognitivas autorizadas",multiple({OP01:"OP01 · Problematización",OP05:"OP05 · Conceptualización"}),false],
      ["catalogs","Catálogos autorizados",multiple({crossref:"Crossref",openalex:"OpenAlex"}),false]],
      "Guardar constitución", data => save("charter", {...data, version:charter?.version || 0,
        questions:questions.filter(item => data.questions.includes(item.id)),
        policy:{level:data.level,catalogs:data.catalogs,operations:data.operations,max_tasks:Number(data.maxTasks.slice(1)),
          max_project_tasks:data.projectTasks ? Number(data.projectTasks) : (charter?.policy.max_project_tasks ?? 30),
          real_budget:charter?.policy.real_budget}}));
  }
  if (origins.length && state.role !== "reviewer") form(view,
    [["trigger","Registro inicial",objectChoices(origins)]], "Diagnosticar proyecto",
    data => save("cycles", {trigger:origins.find(item => item.id === data.trigger)}));
  for (const cycle of latest(state.cycles).reverse()) {
    const detail = card(view, "Diagnóstico · " + cycle.state, cycle.reason);
    if (cycle.frontier.length) {
      const frontier = element("ul");
      for (const entry of cycle.frontier) {
        const target = state.objects.find(item => item.id === entry.object.id && item.version === entry.object.version);
        frontier.append(element("li", [entry.reason, target?.text].filter(Boolean).join(" · ")));
      }
      detail.append(frontier);
    }
    if (cycle.state === "awaiting_review" && cycle.selected?.kind === "bibliography" && state.role !== "reviewer"
        && charter?.policy.catalogs.length) {
      form(detail, [["provider","Catálogo autorizado",labels(charter.policy.catalogs.map(name=>[name,name]))],
        ["query","Consulta pública"],["consent","Enviar solo esta consulta",{no:"No",yes:"Confirmar"}]],
        "Consultar desde el ciclo", data => save("bibliography/search", {
          provider:data.provider, query:data.query, public_query:data.consent === "yes", cycle:cycle.id
        }));
    }
    if (cycle.snapshot.charter === charter?.version &&
        ["bibliography","inspect"].includes(cycle.selected?.kind) &&
        ["awaiting_review","awaiting_sources","awaiting_passages","abstained","awaiting_analysis","stopped"].includes(cycle.state)
        && state.role !== "reviewer") {
      const search = latest(state.bibliography).find(item => item.id === cycle.search);
      const targets = cycle.selected.targets || cycle.snapshot.questions;
      const candidates = [...(search?.registrations || []).map(entry => entry.source), ...targets];
      const passages = objects.filter(item => item.kind === "fragment" && item.documentary && !item.simulation_in_foundation
        && item.refs.some(ref => candidates.some(source => source.id === ref.id && source.version === ref.version)));
      if (passages.length) {
        const options = labels(targets.map(ref => [ref.id, state.objects.find(item =>
          item.id === ref.id && item.version === ref.version)?.text || ref.id]));
        form(detail, [["question","Pregunta del análisis",options],["passages","Pasajes consultados",multiple(objectChoices(passages))],
          ["purpose","Objetivo y pertinencia del contenido"]], "Evaluar pasajes",
          data => save("cycles/" + cycle.id + "/assess",
            {version:cycle.version,question:data.question,purpose:data.purpose,
              passages:passages.filter(item => data.passages.includes(item.id))}));
      } else if (["awaiting_review","awaiting_sources","awaiting_passages"].includes(cycle.state)) {
        detail.append(button("Registrar falta de pasajes", () => save("cycles/" + cycle.id + "/assess",
          {version:cycle.version,passages:[]})));
      }
    }
    const used = cycle.history || [];
    const budget = cycle.budget?.max_tasks ?? charter?.policy.max_tasks ?? 1;
    const available = (cycle.analysis_candidates || []).filter(item => !used.some(row => row.candidate.operation === item.operation));
    const current = cycle.snapshot.charter === charter?.version;
    for (const entry of used) detail.append(element("p", [entry.candidate.operation,
      cognitiveOutcomes[entry.outcome?.result?.state] || entry.outcome?.state || "preparada",
      entry.assessment?.reasons].filter(Boolean).join(" · ")));
    if (cycle.plan) {
      const dependencies = Object.entries(cycle.plan.dependencies).filter(([,needs]) => needs.length)
        .map(([operation,needs]) => operation + " requiere " + needs.join(", "));
      detail.append(element("p",["Plan v" + cycle.plan.version,...dependencies].join(" · ")));
    }
    if (current && ["awaiting_analysis","stopped"].includes(cycle.state)
        && state.role !== "researcher" && cycle.analysis_candidates?.length) {
      const codes = labels(cycle.analysis_candidates.map(item => [item.operation,item.operation]));
      form(detail,[["operation","Paso del plan",codes],["after","Prerequisito",{"":"Sin prerequisito",...codes},false],
        ["reason","Motivo de revisión del plan"]],"Guardar revisión del plan",data => save("cycles/" + cycle.id + "/plan",
        {version:cycle.version,reason:data.reason,dependencies:{...cycle.plan?.dependencies,
          [data.operation]:data.after ? [data.after] : []}}));
    }
    if (current && cycle.state === "awaiting_analysis" && state.role !== "reviewer" && used.length < budget && available.length) {
      form(detail, [["operation","Operación candidata",labels(available.map(item => [item.operation,item.operation + " · " + item.reason]))],
        ["reason","Motivo de selección"]], "Preparar simulación del ciclo", data => save("cycles/" + cycle.id + "/prepare",
        {...data, mode:"simulation", version:cycle.version}));
    }
    if (state.role !== "researcher") {
      const decisions = {};
      if (["awaiting_review","awaiting_sources","awaiting_analysis","cognitive_queued"].includes(cycle.state)) decisions.pause = "Pausar";
      if (current && cycle.state === "paused") decisions.resume = "Reanudar";
      if (["awaiting_review","awaiting_sources","awaiting_analysis","cognitive_queued","awaiting_human_review",
        "abstained","searching","paused"].includes(cycle.state)) {
        decisions.stop = "Detener";
        decisions.cancel = "Cancelar";
      }
      if (cycle.state === "searching" && cycle.search) decisions.recover_search = "Recuperar búsqueda vencida";
      if (current && ["awaiting_human_review","stopped","abstained"].includes(cycle.state)
          && ((used.length < budget && available.length) || (!cycle.analysis_candidates?.length && cycle.selected)))
        decisions.reopen = "Reabrir con una alternativa";
      if (Object.keys(decisions).length) form(detail, [["action","Decisión sobre el ciclo",decisions],["reason","Motivo de decisión"]],
        "Guardar decisión del ciclo", data => save("cycles/" + cycle.id + "/decide", {...data,version:cycle.version}));
    }
  }
}

const uncertaintyKinds = {ignorance:"Ignorancia",statistical:"Incertidumbre estadística",
  conceptual_vagueness:"Vaguedad conceptual",semantic_ambiguity:"Ambigüedad semántica",
  contradiction:"Contradicción",contingency:"Contingencia",indetermination:"Indeterminación",causal_complexity:"Complejidad causal"};
const complexityAdvances = {interdependence:"Nueva interdependencia",contradiction:"Contradicción relevante",
  category_differentiation:"Diferenciación de una categoría",contextual_conditions:"Condiciones contextuales",
  alternative_explanations:"Explicaciones alternativas",uncertainty_delimitation:"Delimitación de incertidumbres",
  causal_model_reformulation:"Reformulación de un modelo causal"};
const complexRelations = {hypothetical_influence:"Influencia hipotética",interdependence:"Interdependencia",
  enabling_condition:"Condición facilitadora",constraining_condition:"Condición restrictiva",
  proposed_mechanism:"Mecanismo propuesto",feedback:"Retroalimentación",multiscale:"Relación multiescalar",
  temporal_dependency:"Dependencia temporal",emergence:"Emergencia"};
const profileStates = {open:"Abierto",under_review:"En revisión",paused:"En pausa",closed:"Cerrado"};
const groundsLabels = {none:"Sin evidencia identificada",favorable:"Favorable",contrary:"Contraria",
  coexisting:"Coexistente",undetermined:"Indeterminada"};

function renderComplexity(view, objects) {
  const choices = objectChoices(objects);
  const ref = id => objects.find(item => item.id === id);
  const profiles = latest(state.epistemic);
  const profileFor = item => profiles.find(profile => profile.subject.id === item.id && profile.subject.version === item.version);
  if (objects.length && state.role !== "reviewer") {
    form(view, [["subject","Objeto para perfilar",choices],["status","Estado operativo",profileStates],
      ["social","Alcance social",null,false],["territorial","Alcance territorial",null,false],
      ["temporal","Alcance temporal",null,false],["perspectives","Perspectivas teóricas, una por línea",null,false],
      ["alternatives","Interpretaciones alternativas, una por línea",null,false],
      ["review","Condiciones del perfil, una por línea",null,false]], "Guardar perfil epistemológico", data => {
      const subject = ref(data.subject);
      const current = profileFor(subject);
      return save("epistemic", {subject,version:current?.version || 0,operational_status:data.status,
        scope:{social:data.social,territorial:data.territorial,temporal:data.temporal},
        perspectives:lines(data.perspectives),alternatives:lines(data.alternatives),review_conditions:lines(data.review)});
    });
    form(view, [["subject","Objeto afectado",choices],["kind","Tipo de incertidumbre",uncertaintyKinds],
      ["justification","Justificación de la incertidumbre"],["consequences","Consecuencias de la incertidumbre"],
      ["operations","Operaciones posibles",multiple(labels(state.catalog.map(item => [item.id,item.id + " · " + item.name]))),false],
      ["review","Condiciones de revisión de la incertidumbre"]], "Registrar incertidumbre", data => {
      const subject = ref(data.subject);
      const current = profileFor(subject);
      return save("epistemic", {subject,version:current?.version || 0,uncertainties:[...(current?.uncertainties || []),
        {kind:data.kind,justification:data.justification,consequences:data.consequences,
          operations:data.operations,review_conditions:lines(data.review)}]});
    });
    const observers = {researcher:"Investigador",social_actor:"Actor social",institution:"Institución",agent:"Agente"};
    const runs = labels([["","Sin ejecución"], ...latest(state.runs).map(run => [run.id,run.agent_id + " · " + run.mode])]);
    form(view, [["observed","Objeto observado",choices],["text","Registro de la observación"],
      ["observerKind","Tipo de observador",observers],["observer","Nombre o identificación del observador"],
      ["run","Ejecución si el observador es agente",runs,false],["context","Contexto de observación"],
      ["perspective","Perspectiva de observación"],["distinctions","Distinciones utilizadas"],
      ["categories","Categorías de observación",null,false],["selection","Aspectos seleccionados"],
      ["excluded","Dimensiones excluidas",null,false],["blindSpots","Propuestas sobre puntos ciegos",null,false],
      ["refs","Referencias de observación",multiple(choices),false],["limitations","Limitaciones de la observación",null,false]],
      "Registrar observación", data => save("observations", {observed:ref(data.observed),text:data.text,
        observer:{kind:data.observerKind,name:data.observer,run:state.runs.find(item => item.id === data.run)},
        context:data.context,perspective:data.perspective,distinctions:lines(data.distinctions),
        categories:lines(data.categories),selection:lines(data.selection),excluded:lines(data.excluded),
        blind_spots:lines(data.blindSpots),refs:objects.filter(item => data.refs.includes(item.id)),limitations:lines(data.limitations)}));
    form(view, [["left","Origen de la relación compleja",choices],["right","Destino de la relación compleja",choices],
      ["kind","Tipo de relación compleja",complexRelations],["rationale","Fundamento de la relación compleja"],
      ["social","Escala social de la relación",null,false],["territorial","Escala territorial de la relación",null,false],
      ["temporal","Secuencia o alcance temporal",null,false]], "Proponer relación compleja", data => save("links",
      {left:ref(data.left),right:ref(data.right),kind:data.kind,
        complexity:{rationale:data.rationale,scope:{social:data.social,territorial:data.territorial,temporal:data.temporal}}}));
    form(view, [["subject","Objeto de la recomendación",choices],["purpose","Objetivo de la recomendación"],
      ["inputs","Insumos adicionales",multiple(choices),false]], "Recomendar movimiento", data => save("complexity/recommend",
      {subject:ref(data.subject),purpose:data.purpose,inputs:objects.filter(item => data.inputs.includes(item.id))}));
  }
  for (const profile of profiles) {
    const subject = state.objects.find(item => item.id === profile.subject.id && item.version === profile.subject.version);
    const live = state.object_status.find(item => item.id === profile.subject.id && item.version === profile.subject.version);
    const detail = card(view,"Perfil epistemológico", [subject?.text || profile.subject.id,"v" + profile.version,
      profileStates[profile.operational_status],profile.epistemological_status,
      live?.status === "authorized" ? "Autorizado · " + live.incorporation_decision : live?.status,
      live?.contested ? "Controvertido" : ""].filter(Boolean).join(" · "));
    const support = profile.grounding;
    const summary = support?.comparison === "scope_dependent" ? "Fundamentación dependiente del alcance" :
      groundsLabels[support?.status || support?.stance || "undetermined"];
    detail.append(element("p",summary));
    if (support?.coverage === "partial") {
      detail.append(element("p","Cobertura parcial por selección explícita."));
      for (const excluded of support.excluded) detail.append(element("p",
        ["Fuera de la selección",groundsLabels[excluded.polarity],excluded.scope,excluded.justification].join(" · ")));
    }
    if (profile.sufficiency?.status && profile.sufficiency.status !== "unassessed")
      detail.append(element("p",(profile.sufficiency.status === "sufficient" ? "Suficiencia revisada" : "Fundamento insuficiente")
        + " · " + profile.sufficiency.reason));
    if (state.role !== "researcher" && live?.status !== "superseded") {
      const decisions = {insufficient:"Insuficiente",unassessed:"Pendiente de evaluación"};
      if (support?.groups?.some(group => group.favorable.length)) decisions.sufficient = "Suficiente para el alcance";
      form(detail, [["status","Suficiencia de la fundamentación",decisions],["reason","Motivo de suficiencia"]],
        "Registrar decisión de suficiencia", data => save("epistemic/sufficiency",
        {...data,subject:profile.subject,version:profile.version}));
    }
    for (const group of support?.groups || []) detail.append(element("p",group.scope + " · " + groundsLabels[group.stance]));
    for (const value of Object.values(profile.scope || {}).filter(Boolean)) detail.append(element("p",value));
    for (const text of [...(profile.perspectives || []),...profile.alternatives,...profile.review_conditions])
      detail.append(element("p",text));
    for (const issue of profile.uncertainties) detail.append(element("p",[
      uncertaintyKinds[issue.kind] || issue.kind,issue.justification || issue.description,issue.consequences,
      issue.review_conditions?.join(", ")].filter(Boolean).join(" · ")));
    if (state.activity.some(row => row.kind === "epistemic.review_required" && row.profile === profile.id &&
        row.profile_version === profile.version)) detail.append(element("p","Revisión pendiente por cambio de evidencia."));
  }
  for (const item of objects.filter(item => item.observation_frame)) {
    const frame = item.observation_frame;
    const detail = card(view,frame.order === 2 ? "Observación de segundo orden" : "Observación",
      [item.text,frame.observer.name,frame.perspective,frame.context].join(" · "));
    const observed = state.objects.find(row => row.id === frame.observed.id && row.version === frame.observed.version);
    detail.append(element("p",(observed?.text || frame.observed.id) + " · v" + frame.observed.version));
    detail.append(element("p",frame.distinctions.join(" · ")));
    for (const blindSpot of frame.blind_spots) detail.append(element("p","Propuesta · " + blindSpot.proposal));
  }
  for (const link of latest(state.links).filter(item => item.complexity)) {
    const detail = card(view,complexRelations[link.kind],link.complexity.rationale);
    detail.append(element("p",[link.complexity.statute === "hypothetical" ? "Hipotética" : "Interpretativa",link.state,
      ...Object.values(link.complexity.scope).filter(Boolean)].join(" · ")));
  }
  for (const plan of latest(state.complexity_plans)) {
    const detail = card(view,plan.selected?.purpose || "Abstención",plan.reason);
    const archive = plan.candidates.filter(item => item.movement !== plan.selected?.movement &&
      !plan.archived.some(entry => entry.movement === item.movement));
    for (const item of plan.candidates) detail.append(element("p",
      [item.purpose,item.operations?.join(", "),item.consequences,item.stop].filter(Boolean).join(" · ")));
    if (plan.state === "recommended" && archive.length && state.role !== "reviewer")
      form(detail, [["movement","Alternativa secundaria",labels(archive.map(item => [item.movement,item.purpose]))],
        ["reason","Motivo para archivar"]], "Archivar alternativa", data => save("complexity/" + plan.id + "/archive",
        {...data,version:plan.version}));
  }
}

function renderEvidence(view, objects) {
  const profile = state.profiles.at(-1);
  form(view, [["epistemologies","Enfoques epistemológicos, uno por línea",null,false],
    ["methodologies","Enfoques metodológicos, uno por línea",null,false],
    ["dimensions","Dimensiones de validez",multiple(dimensions)],
    ["operations","Operaciones habilitadas",multiple(Object.fromEntries(state.catalog
      .filter(def => def.state === "functional").map(def => [def.id,def.name])))],
    ["abduction","Definición operativa de abducción",null,false]], "Guardar perfil",
    data => save("profiles", {...data, version:profile?.version || 0,
      operational_definitions:{...profile?.operational_definitions, ...(data.abduction ? {OP13:data.abduction} : {})},
      epistemologies:lines(data.epistemologies), methodologies:lines(data.methodologies)}));
  if (profile) card(view, "Perfil vigente", [...profile.epistemologies, ...profile.methodologies,
    ...profile.dimensions.map(key => dimensions[key])].join("\n"));
  const claims = objects.filter(o => o.kind === "claim");
  for (const profile of latest(state.epistemic)) {
    const subject = state.objects.find(item => item.id === profile.subject.id && item.version === profile.subject.version);
    const stances = {favorable:"Favorable",contrary:"Contraria",coexisting:"Coexistente",undetermined:"Indeterminada"};
    const detail = card(view, "Fundamentación · " + stances[profile.grounding?.stance || "undetermined"],
      subject?.text || profile.subject.id);
    for (const group of profile.grounding?.groups || [])
      detail.append(element("p", [stances[group.stance],group.method,group.scope].join(" · ")));
    if (state.activity.some(row => row.kind === "epistemic.review_required" &&
        row.profile === profile.id && row.profile_version === profile.version))
      detail.append(element("p", "Revisión pendiente por cambio de evidencia o relaciones."));
  }
  if (claims.length) form(view, [["claim","Afirmación",objectChoices(claims)]], "Solicitar evaluación",
    data => save("assessments", {claim:claims.find(o => o.id === data.claim)}));
  for (const assessment of latest(state.assessments)) {
    const detail = card(view, "Evaluación de validez",
      (claims.find(o => o.id === assessment.claim.id)?.text || assessment.claim.id)
      + " · versión " + assessment.claim.version);
    if (assessment.state === "requested") {
      const fields = assessment.dimensions.flatMap(key => [[key, dimensions[key],
        {assessed:"Evaluada", not_applicable:"No aplicable", undetermined:"Indeterminada"}],
        [key + "_reason","Justificación · " + dimensions[key]]]);
      fields.push(["integrity","Integridad del registro"], ["fidelity","Fidelidad interpretativa"],
        ["empirical_grounding","Fundamentación empírica"]);
      form(detail, fields, "Registrar evaluación", data => save("assessments/" + assessment.id + "/record",
        {...data, version:assessment.version, dimensions:Object.fromEntries(assessment.dimensions.map(key =>
          [key, {status:data[key], justification:data[key + "_reason"]}]))}));
    } else for (const [key, value] of Object.entries(assessment.dimensions))
      detail.append(element("p", dimensions[key] + " · " + value.status + " · " + value.justification));
  }
}

const operationFields = {original_question:"Pregunta original", naturalized_categories:"Categorías naturalizadas",
  boundaries:"Límites", omissions:"Dimensiones omitidas", alternative_questions:"Preguntas alternativas",
  methodological_consequences:"Consecuencias metodológicas", formation:"Tipo de construcción", definition:"Definición",
  genealogy:"Genealogía", dimensions:"Dimensiones", nearby_concepts:"Conceptos próximos", distinctions:"Diferencias",
  theoretical_basis:"Fundamento teórico", empirical_basis:"Fundamento empírico", examples:"Ejemplos",
  counterexamples:"Contraejemplos", operationalization:"Problemas de operacionalización", context:"Contexto",
  unit:"Unidad de análisis", scope:"Alcance", interpretation:"Interpretación", expectation:"Expectativa previa",
  anomaly:"Anomalía", surprise:"Por qué resulta inesperada", alternatives:"Alternativas", available_basis:"Fundamentos",
  observables:"Consecuencias observables", tests:"Operaciones de contraste", definitions:"Definiciones",
  interpretive_adequacy:"Adecuación interpretativa", grounding:"Fundamentación", source_dependencies:"Dependencias",
  generalization_risk:"Riesgo de generalización", normative_distinction:"Distinción normativa", previous:"Versión anterior",
  replacement:"Reformulación", change_reason:"Motivo del cambio"};
const operationLists = new Set(["naturalized_categories","omissions","alternative_questions","methodological_consequences",
  "genealogy","dimensions","nearby_concepts","examples","counterexamples","operationalization","alternatives","observables",
  "tests","source_dependencies"]);
const operationStates = {proposed:"Propuesta", started:"En ejecución", completed:"Resultados para revisión",
  reviewed:"Revisada", rejected:"Rechazada", abstained:"No iniciada"};

function renderOperations(view, objects) {
  if (objects.length && state.role !== "reviewer") {
    form(view, [["subject","Objeto para TCE",objectChoices(objects)],
      ["operation","Operación cognitiva",{"":"Seleccionar por objeto",OP01:"Problematización",OP05:"Conceptualización"},false],
      ["agent","Agente",{analyst:"Analista",methodologist:"Metodólogo"}], ["objective","Objetivo de TCE"],
      ["framework","Perspectivas teóricas, una por línea",null,false],
      ["inputs","Contexto adicional autorizado",multiple(objectChoices(objects)),false]],
      "Preparar operación TCE", async data => {
        const result = await update("cognitive", {...data, operation:data.operation || undefined,
          subject:objects.find(item => item.id === data.subject),
          inputs:objects.filter(item => data.inputs.includes(item.id)), framework:lines(data.framework)});
        if (result.state === "abstained") {
          view.append(element("p", result.reason));
          return;
        }
        tab = "Orquestador";
        await open(active);
      });
  }
  const definitions = state.catalog.filter(def => def.state === "functional");
  const operations = latest(state.operations);
  const previous = operations.filter(op => ["completed","reviewed"].includes(op.state));
  const cases = latest(state.triangulations).filter(item => ["pending_review","reviewed"].includes(item.state));
  const definitionChoices = labels(definitions.filter(def => def.id !== "OP16" || cases.length)
    .map(def => [def.id,def.id + " · " + def.name]));
  if (objects.length) {
    form(view, [["operation","Operación",definitionChoices], ["objective","Objetivo"],
      ["technique","Técnica"], ["framework","Marco teórico",null,false],
      ["inputs","Insumos versionados",multiple(objectChoices(objects))],
      ["parents","Operaciones antecedentes",multiple(labels(previous.map(op => [op.id,op.objective]))),false],
      ["mode","Modo", {exploratory:"Exploratorio",formal:"Científico formal"}],
      ["triangulation","Caso CE-002 para OP16", {"":"Sin caso", ...labels(cases.map(item => [item.id,item.purpose]))},false]],
      "Proponer operación", data => save("operations", {...data, framework:lines(data.framework),
        inputs:objects.filter(o => data.inputs.includes(o.id)), triangulation:cases.find(item => item.id === data.triangulation)}));
    form(view, [["subject","Objeto",objectChoices(objects)], ["purpose","Propósito investigativo"]],
      "Consultar operaciones pertinentes", async data => {
        const response = await update("operations/recommend", {...data,subject:objects.find(o => o.id === data.subject)});
        byId("message").textContent = response.operations.map(def => def.name).join(" · ") || "El orquestador se abstuvo.";
      });
  }
  const allowed = {proposed:["start","abstain"], started:["complete"], completed:["accept","reject"]};
  for (const item of operations) {
    const definition = definitions.find(def => def.id === item.definition);
    const detail = card(view, definition.name + " · " + item.objective, [
      operationStates[item.state] + " · v" + item.version,
      item.responsible + " · " + item.technique + (item.origin === "simulation" ? " · Simulación" : ""),
      item.output?.summary, item.output?.justification,
      ...(item.output?.limitations || [])].filter(Boolean).join("\n"));
    if (item.output) {
      const expandable = element("details");
      expandable.append(element("summary","Resultado y referencias"), element("pre",JSON.stringify(item.output,null,2)));
      detail.append(expandable);
    }
    if (!allowed[item.state]) continue;
    const fields = [["action","Decisión",labels(allowed[item.state].map(key => [key,actions[key]]))], ["reason","Motivo"]];
    if (item.state === "started") {
      fields.push(["summary","Resultado"], ["justification","Justificación analítica"],
        ["assumptions","Supuestos explícitos, uno por línea",null,false],
        ["implicit_assumptions","Supuestos implícitos, uno por línea",null,false],
        ["limitations","Limitaciones, una por línea",null,false]);
      for (const key of definition.fields) {
        const choices = key === "formation" ? {actor_term:"Término del actor",descriptive_code:"Código descriptivo",
          analytical_category:"Categoría analítica",theoretical_concept:"Concepto teórico",
          theoretical_proposition:"Proposición teórica"} : null;
        fields.push([key,operationFields[key] + (operationLists.has(key) ? " (uno por línea)" : ""),
          choices,!operationLists.has(key)]);
      }
      if (definition.id === "OP19") fields.push(["target","Versión a reformular",labels(item.inputs
        .map(ref => [ref.id + ":" + ref.version, ref.id + " · v" + ref.version]))]);
    }
    form(detail, fields, "Guardar operación", data => save("operations/" + item.id + "/transition", {
      action:data.action, reason:data.reason, version:item.version, output:data.action === "complete" ? {
        summary:data.summary, justification:data.justification, assumptions:lines(data.assumptions),
        implicit_assumptions:lines(data.implicit_assumptions), limitations:lines(data.limitations),
        details:{...labels(definition.fields.map(key => [key,operationLists.has(key) ? lines(data[key]) : data[key]])),
          target:item.inputs.find(ref => ref.id + ":" + ref.version === data.target)}
      } : undefined}));
  }
  const catalog = element("details");
  catalog.append(element("summary","Catálogo de operaciones"));
  for (const definition of state.catalog) catalog.append(element("p", definition.id + " · " + definition.name
    + " · " + (definition.state === "functional" ? "Disponible" : "Capacidad futura")));
  view.append(catalog);
}

function renderTriangulation(view, objects) {
  const subjects = objects.filter(o => ["question","claim","observation","concept"].includes(o.kind));
  const ref = id => objects.find(o => o.id === id);
  const compare = objectChoices(objects);
  if (subjects.length && objects.length > 1) {
    form(view, [["subject","Pregunta, afirmación o fenómeno",objectChoices(subjects)],
      ["modalities","Modalidades",multiple(modalities)], ["purpose","Propósito"], ["justification","Pertinencia"],
      ["criteria","Criterios de comparación"], ["frameworks","Marcos teóricos, uno por línea",null,false],
      ["limitations","Limitaciones, una por línea",null,false],
      ["first","Primer insumo",compare], ["first_method","Método del primer insumo"],
      ["first_scale","Escala del primer insumo"], ["first_unit","Unidad del primer insumo"],
      ["second","Segundo insumo",compare], ["second_method","Método del segundo insumo"],
      ["second_scale","Escala del segundo insumo"], ["second_unit","Unidad del segundo insumo"],
      ["dependency","Dependencia documentada",{"":"Sin dependencia registrada",same:"El segundo deriva del primero"},false],
      ["dependency_reason","Justificación de la dependencia",null,false],
      ["participation","Participación",{human_review:"Investigador responsable",
        human_researchers:"Varios investigadores humanos"}],
      ["researchers","Participantes humanos, uno por línea"]], "Proponer triangulación", data => {
      const inputs = ["first","second"].map(key => ({ref:ref(data[key]), method:data[key+"_method"],
        scale:data[key+"_scale"], unit:data[key+"_unit"]}));
      return save("triangulations", {...data, subject:ref(data.subject),
        inputs, methods:inputs.map(input => input.method), frameworks:lines(data.frameworks),
        limitations:lines(data.limitations), participants:lines(data.researchers).map(name => ({kind:"human",name})),
        dependencies:data.dependency ? [{input:ref(data.second), origin:ref(data.first),
          reason:data.dependency_reason}] : []});
    });
  }
  const stage = {proposed:"Propuesta", approved:"Autorizada", pending_review:"Resultados pendientes de revisión",
    reviewed:"Revisada", rejected:"Rechazada", not_pertinent:"No pertinente"};
  const allowed = {proposed:["approve","abstain"], approved:["complete"], pending_review:["accept","reject","revise"]};
  for (const item of latest(state.triangulations)) {
    const route = "triangulations/" + item.id + "/";
    const detail = card(view, item.purpose, [stage[item.state] + " · v" + item.version,
      item.modalities.map(key => modalities[key]).join(" · "), item.justification,
      "Comparación: " + item.criteria, ...item.inputs.map(input => input.method + " · " + input.scale + " · " + input.unit),
      ...item.source_groups.map(group => group.independence === "shared_origin"
        ? "Origen compartido entre " + group.inputs.length + " insumos" : "Independencia sin verificar"),
      ...item.results.map(entry => results[entry.type] + " · " + entry.description)].join("\n"));
    if (item.state === "approved") detail.append(button("Preparar contraste simulado",
      () => save(route + "assist", {version:item.version})));
    const assisted = state.runs.filter(run => run.case === item.id).at(-1);
    if (assisted) card(detail, "Asistencia simulada", [
      "Métodos registrados: " + assisted.roles.integrator.method.join(" · "),
      ...assisted.roles.contradictor.review_prompts,
      ...assisted.uncertainties].join("\n"));
    if (allowed[item.state]) {
      const fields = [["action","Decisión",Object.fromEntries(allowed[item.state].map(key => [key,actions[key]]))],
        ["reason","Motivo"]];
      if (item.state === "approved") fields.push(["results","Resultados",multiple(results)],
        ["description","Describa cada resultado seleccionado en una línea, en el orden de la lista"]);
      form(detail, fields, "Guardar decisión", data => {
        const descriptions = lines(data.description || "");
        return save(route + "transition", {...data, version:item.version,
          results:data.results?.map((type,index) => ({type, description:descriptions[index]}))});
      });
    }
    if (["pending_review","reviewed"].includes(item.state)) form(detail,
      [["result","Resultado de origen",Object.fromEntries(item.results.map((entry,index) =>
        [index, results[entry.type] + " · " + entry.description]))], ["title","Título"],
      ["type","Tipo de avance",Object.fromEntries(Array.from({length:8},(_,i) => ["AV0"+(i+1),"AV0"+(i+1)]))],
      ["transformation","Transformación"], ["argument","Fundamentación"]], "Proponer avance",
      data => save(route + "derive", {version:item.version, result:Number(data.result),
        proposal:{...data, types:[data.type]}}));
  }
}

function render() {
  const navigation = byId("navigation");
  navigation.replaceChildren(...tabs.filter(name => name !== "Revisión humana" || state.role !== "researcher").map(name => {
    const node = button(name, () => { tab = name; render(); });
    if (name === tab) node.setAttribute("aria-current", "page");
    return node;
  }));
  const view = byId("view");
  view.replaceChildren(element("h2", tab));
  const objects = latest(state.objects);
  const events = latest(state.events);
  const tasks = latest(state.tasks);
  const status = new Map(state.object_status.map(item => [item.id + ":" + item.version, item]));
  if (tab === "Escritorio") {
    card(view, "Avance operativo", tasks.filter(t => t.state === "completed").length + " tareas completadas.");
    card(view, "Madurez metodológica", objects.filter(o => o.kind === "question" || o.kind === "hypothesis")
      .map(o => kinds[o.kind] + " · " + o.text).join("\n") || "Sin preguntas ni hipótesis registradas.");
    card(view, "Avance epistemológico", events.filter(e => e.state === "incorporated").length
      + " transformaciones incorporadas mediante revisión humana.");
    return;
  }
  if (tab === "Avances propuestos") {
    const refs = {"": "Sin referencia"};
    for (const item of objects) refs[item.id] = kinds[item.kind] + " · " + item.text.slice(0, 85);
    form(view, [["title","Título"], ["transformation","Transformación"], ["argument","Fundamentación"],
      ["types","Tipo", Object.fromEntries(["Problematización","Conceptualización","Fundamentación empírica",
        "Comprensión interpretativa","Integración","Contraste","Delimitación de incertidumbre",
        "Reformulación metodológica"].map((name,i) => ["AV0" + (i+1), name]))],
      ["complexityAdvances","Avances de complejidad",multiple(complexityAdvances),false],
      ["refs","Referencias",multiple(objectChoices(objects)),false],
      ["counterevidence","Contraevidencia",multiple(objectChoices(objects)),false],
      ["limitations","Limitaciones, una por línea",null,false],
      ["consequences","Consecuencias investigativas",null,false],
      ["foundations","Operaciones de fundamento",multiple(labels(latest(state.operations)
        .filter(op => ["completed","reviewed"].includes(op.state)).map(op => [op.id,op.objective]))),false],
      ["mode","Modo de incorporación",{exploratory:"Exploratorio",formal:"Científico formal"}],
      ["kind","Tipo si se incorpora un objeto nuevo",{concept:"Concepto",question:"Pregunta",memo:"Memo",
        hypothesis:"Hipótesis",claim:"Afirmación",controversy:"Controversia",line:"Línea"}],
      ["target","Objeto anterior",Object.fromEntries(
        Object.entries(refs).filter(([id]) => !id || objects.some(o => o.id === id && o.state !== "original"))),false]],
      "Registrar propuesta", data => save("events", {...data, types:data.complexityAdvances.length ? undefined : [data.types],
        complexity_advances:data.complexityAdvances,
        refs:objects.filter(o => data.refs.includes(o.id)), target:objects.find(o => o.id === data.target),
        counterevidence:objects.filter(o => data.counterevidence.includes(o.id)), limitations:lines(data.limitations),
        operations:latest(state.operations).filter(op => data.foundations.includes(op.id))}));
    for (const event of events) {
      const detail = card(view, event.title, [
        event.id + " · " + states[event.state] + " · Versión " + event.version,
        event.origin === "bibliographic_pilot" ? "Piloto bibliográfico asistido"
          : event.origin === "simulation" ? "Propuesta simulada" : event.origin === "real"
          ? "Propuesta de IA" : event.origin === "triangulation"
          ? "Propuesta derivada de triangulación" : "Propuesta humana",
        event.simulation_in_foundation ? "Incluye operaciones o insumos simulados" : "",
        "Estado anterior: " + (event.before?.text || "Objeto nuevo"),
        "Transformación: " + event.transformation, "Argumento: " + event.argument,
        "Limitaciones: " + event.limitations.join(" · "),
        ...(event.complexity_advances || []).map(kind => complexityAdvances[kind]),
        event.operation?.jensen_role ? "Jensen · " + event.operation.jensen_role : "",
        event.operation?.concept_relation ? "Refina la formulación de " + event.operation.baseline.event
          + " v" + event.operation.baseline.version : "",
        ...event.refs.map(ref => "Referencia: " + ref.id + " v" + ref.version + " · " + ref.provenance),
        ...event.counterevidence.map(ref => "Contraevidencia: " + ref.id + " v" + ref.version)
      ].join("\n"));
      if (event.origin === "bibliographic_pilot") showBibliographicPassages(detail, event.refs);
      if (state.role !== "researcher" && review[event.state]) {
        const available = review[event.state].filter(a =>
          a !== "accept" || event.mode !== "formal" || event.state === "in_review");
        const fields = [["action","Decisión",Object.fromEntries(available.map(a => [a,actions[a]]))],
          ["reason","Motivo"]];
        if (event.state === "reformulation") fields.push(["transformation","Transformación revisada"],
          ["argument","Fundamentación revisada"]);
        form(detail, fields, "Guardar decisión humana",
          data => save("events/" + event.id + "/review", {...data, version:event.version}));
      }
    }
    return;
  }
  if (tab === "Historial") {
    for (const decision of [...state.decisions].reverse())
      card(view, actions[decision.action], decision.actor + " · " + decision.date + "\n"
        + (decision.event || decision.case || decision.operation) + " v" + decision.evaluated + "\n" + decision.reason);
    for (const event of [...state.events].reverse().filter(e => e.after))
      card(view, event.title, (event.before ? "v" + event.before.version + " " + event.before.text : "Objeto nuevo")
        + "\n→ v" + event.after.version + " " + event.after.text);
    for (const alert of state.activity.filter(row => row.kind === "review.alert"))
      card(view, "Alerta de revisión", alert.event + " · Cambió la evidencia " + alert.evidence);
    return;
  }
  if (tab === "Orquestador") {
    renderAdaptive(view, objects);
    for (const task of tasks) {
      const detail = card(view, task.request ? task.request.operation + " · " + task.agent : task.agent || "Sin agente",
        task.state + " · " + task.attempts + " intentos");
      if (state.role !== "reviewer" && ["queued","retry","running"].includes(task.state)) detail.append(
        button(task.state === "running" ? "Consultar o recuperar ejecución" :
          task.grant ? "Ejecutar operación externa" : "Ejecutar simulación",
          () => save("tasks/" + task.id + "/run", {propose:true})));
    }
    const origins = {simulation:"Simulación", transport_test:"Prueba de transporte", external_provider:"Inferencia externa"};
    for (const run of latest(state.runs)) {
      const origin = origins[run.execution_origin] || (run.mode === "simulation" ? "Simulación" : "Procedencia sin registrar");
      card(view, run.agent_id + " · " + origin,
        [run.model,cognitiveOutcomes[run.outcome?.state],run.uncertainties.join(" · ")].filter(Boolean).join(" · "));
    }
    for (const activity of [...state.activity].reverse())
      card(view, activity.kind, activity.actor + " · " + activity.date);
    return;
  }
  if (tab === "Revisión humana") {
    renderReview(view);
    return;
  }
  if (tab === "Evidencia y validez") {
    renderEvidence(view, objects);
    return;
  }
  if (tab === "Complejidad") {
    renderComplexity(view, objects);
    return;
  }
  if (tab === "Triangulación") {
    renderTriangulation(view, objects);
    return;
  }
  if (tab === "Operaciones") {
    renderOperations(view, objects);
    return;
  }
  const filters = {Cuaderno:["reflection"], Fuentes:["source","fragment"],
    "Preguntas e hipótesis":["question","hypothesis","line"]};
  const selected = filters[tab] || Object.keys(kinds);
  if (tab === "Fuentes") {
    renderBibliography(view);
    renderDocuments(view, objects);
  }
  const choices = Object.fromEntries(selected.map(k => [k,kinds[k]]));
  const sourceChoices = {"":"Sin fuente", ...Object.fromEntries(objects.filter(o => o.kind === "source")
    .map(o => [o.id,o.text.slice(0, 85)]))};
  form(view, [["kind","Tipo", choices], ["text","Contenido"], ["source","Fuente original",sourceChoices,false],
    ["level","Nivel del registro",levels,false], ["natures","Naturaleza",multiple(natures),false],
    ["basis","Procedencia",{"":"Sin clasificar",primary:"Primaria",secondary:"Secundaria"},false],
    ["method","Método de producción",null,false], ["unit","Unidad de observación",null,false],
    ["context","Contexto",null,false]],
    "Registrar", data => save("objects", {...data, refs:objects.filter(o => o.id === data.source),
      classification:{level:data.level || null, natures:data.natures,
        provenance:{basis:data.basis || null, ...Object.fromEntries(["method","unit","context"]
          .filter(key => data[key].trim()).map(key => [key,data[key]]))}}}));
  if (tab === "Objetos" && objects.length > 1) {
    const endpoints = Object.fromEntries(objects.map(o => [o.id, kinds[o.kind] + " · " + o.text.slice(0, 85)]));
    const types = ["supports","contradicts","derives_from","contextualizes","operationalizes",
      "responds_to","refines","supersedes","questions","relates_to"];
    form(view, [["left","Objeto de origen",endpoints], ["right","Objeto de destino",endpoints],
      ["kind","Relación",Object.fromEntries(types.map(t => [t,t]))],
      ["functions","Función epistemológica",multiple(labels([["descriptive","Descriptiva"],["interpretive","Interpretativa"],
        ["contextual","Contextual"],["corroborative","Corroborativa"],["explanatory","Explicativa"],
        ["contradictory","Contradictoria"],["problematizing","Problematizadora"]])),false],
      ["basis","Base de la fundamentación",labels([["undetermined","Indeterminada"],["empirical","Empírica"],
        ["theoretical","Teórica"],["mixed","Mixta"]])], ["justification","Justificación",null,false],
      ["method","Método",null,false], ["scope","Alcance",null,false], ["limitations","Limitaciones",null,false]],
      "Proponer relación", data => save("links", {kind:data.kind, left:objects.find(o => o.id === data.left),
        right:objects.find(o => o.id === data.right),
        evidence:data.functions.length ? {...data, basis:[data.basis], limitations:lines(data.limitations)} : undefined}));
    for (const link of latest(state.links)) {
      const detail = card(view, link.kind, link.state + " · " + link.left.id + " v" + link.left.version
        + " → " + link.right.id + " v" + link.right.version + (link.evidence
          ? "\n" + link.evidence.justification + "\n" + link.evidence.limitations.join(" · ") : ""));
      if (link.state === "proposed") form(detail, [["action","Decisión",{accept:"Aceptar", reject:"Rechazar"}],
        ["reason","Motivo"]], "Revisar relación",
        data => save("links/" + link.id + "/review", {...data, version:link.version}));
    }
  }
  for (const item of objects.filter(o => selected.includes(o.kind))) {
    const detail = card(view, kinds[item.kind], item.text);
    const current = status.get(item.id + ":" + item.version);
    const wording = {original:"Registro original", authorized:"Conocimiento de trabajo autorizado",
      superseded:"Versión superada", exploratory:"Registro exploratorio"};
    detail.append(element("small", "v" + item.version + " · " + wording[current.status]
      + (current.contested ? " · Controvertido" : "") + " · " + item.provenance));
    if (item.proposed_origin === "simulation" || item.simulation_in_foundation)
      detail.append(element("p", "Procedencia simulada. Uso exploratorio."));
    if (item.classification?.level) detail.append(element("p", levels[item.classification.level]
      + " · " + item.classification.natures.map(n => natures[n]).join(", ")));
    if (item.documentary) {
      detail.append(element("p", (item.documentary.level === "abstract" ? "Resumen consultado" : "Texto completo consultado")
        + " · " + item.documentary.locator));
      if (item.documentary.paraphrase)
        detail.append(element("h4","Paráfrasis"),element("p",item.documentary.paraphrase));
      if (state.role !== "reviewer") form(detail, [["text","Interpretación del pasaje"]],
        "Registrar interpretación", data => save("documents/interpretation", {...data,passage:item}));
    }
    if (tab === "Objetos") detail.append(button("Consultar linaje", async () => {
      const lineage = await api("/" + active + "/objects/" + item.id + "/lineage");
      const trace = card(detail, "Linaje", lineage.objects.map(row => kinds[row.kind] + " v" + row.version + " · "
        + row.text).join("\n"));
      for (const operation of lineage.operations)
        trace.append(element("p", operation.definition + " v" + operation.version + " · " + operation.objective));
      for (const decision of lineage.decisions)
        trace.append(element("p", decision.actor + " · " + decision.action + " · " + decision.reason));
    }));
    if (item.kind === "source") form(detail, [["text","Nueva versión de la fuente"],
      ["verification","Referencia y método de verificación humana",null,false]], "Versionar",
      data => save("objects", {...data, verification:data.verification || undefined,
        id:item.id, version:item.version, kind:item.kind, refs:item.refs}));
    detail.append(button("Solicitar análisis", async () => {
      const project = active;
      const task = await update("objects/" + item.id + "/queue", {});
      if (active === project) {
        tab = "Orquestador";
        if (task.state === "queued" || task.state === "retry") {
          await save("tasks/" + task.id + "/run", {propose:true});
        } else await open(project);
      }
    }));
  }
}
