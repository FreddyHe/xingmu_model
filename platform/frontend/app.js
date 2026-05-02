const state = {
  models: [],
  activeModel: null,
  activeClass: null,
};

const el = (id) => document.getElementById(id);

function fmt(value) {
  if (value === null || value === undefined || value === "") return "-";
  const n = Number(value);
  if (Number.isFinite(n)) return n.toFixed(3).replace(/0+$/, "").replace(/\.$/, "");
  return value;
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.json();
}

function setStatus(text, kind = "") {
  const node = el("serverStatus");
  node.textContent = text;
  node.className = `status-pill ${kind}`.trim();
}

function renderModels() {
  const list = el("modelList");
  list.innerHTML = "";
  state.models.forEach((model) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `model-card ${state.activeModel?.model_group === model.model_group ? "active" : ""}`;
    button.innerHTML = `
      <strong>${model.model_group}</strong>
      <span>${model.classes.length} classes · ${model.status}</span>
    `;
    button.addEventListener("click", () => selectModel(model.model_group));
    list.appendChild(button);
  });
}

function renderActiveModel() {
  const model = state.activeModel;
  if (!model) return;
  el("activeModelId").textContent = model.model_id;
  el("activeModelName").textContent = model.display_name || model.model_group;
  el("metricMap50").textContent = fmt(model.mAP50);
  el("metricMap5095").textContent = fmt(model.mAP50_95);
  el("metricImgsz").textContent = model.imgsz || "-";
  el("classCount").textContent = `${model.classes.length}`;
  el("backendLabel").textContent = el("backendSelect").value.toUpperCase();

  const grid = el("classGrid");
  grid.innerHTML = "";
  model.classes.forEach((item) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `class-chip ${state.activeClass?.class_name === item.class_name ? "active" : ""}`;
    button.innerHTML = `<span>${item.class_name}</span><small>${item.verified_examples || 0} examples</small>`;
    button.addEventListener("click", () => selectClass(item.class_name));
    grid.appendChild(button);
  });
}

async function selectModel(modelGroup) {
  state.activeModel = state.models.find((model) => model.model_group === modelGroup) || state.models[0];
  state.activeClass = state.activeModel?.classes[0] || null;
  renderModels();
  renderActiveModel();
  await renderExamples();
}

async function selectClass(className) {
  state.activeClass = state.activeModel.classes.find((item) => item.class_name === className);
  renderActiveModel();
  await renderExamples();
}

async function renderExamples() {
  const gallery = el("exampleGallery");
  if (!state.activeModel || !state.activeClass) {
    gallery.innerHTML = `<div class="empty-state">No model selected</div>`;
    return;
  }
  el("exampleTitle").textContent = state.activeClass.class_name;
  el("exampleStatus").textContent = "loading";
  try {
    const data = await getJson(
      `/api/model-demo/examples?modelGroup=${encodeURIComponent(state.activeModel.model_group)}&className=${encodeURIComponent(state.activeClass.class_name)}`
    );
    const classEntry = data.classes[0];
    const examples = classEntry?.examples || [];
    el("exampleStatus").textContent = classEntry?.status || "missing";
    if (!examples.length) {
      gallery.innerHTML = `<div class="empty-state">${classEntry?.reason || "No verified example yet"}</div>`;
      return;
    }
    gallery.innerHTML = "";
    examples.forEach((example, idx) => {
      const card = document.createElement("article");
      card.className = "example-card";
      card.innerHTML = `
        <img src="${example.annotated_url}" alt="${state.activeClass.class_name} example ${idx + 1}" />
        <footer>
          <span>${state.activeClass.class_name}</span>
          <span>${example.target_detections?.length || 0} hits</span>
        </footer>
      `;
      gallery.appendChild(card);
    });
  } catch (error) {
    el("exampleStatus").textContent = "error";
    gallery.innerHTML = `<div class="empty-state">${error.message}</div>`;
  }
}

async function loadModels() {
  setStatus("connecting");
  const data = await getJson("/api/model-demo/models");
  state.models = data.models || [];
  setStatus("ready", "ok");
  if (!state.activeModel && state.models.length) {
    state.activeModel = state.models[0];
    state.activeClass = state.activeModel.classes[0] || null;
  } else if (state.activeModel) {
    state.activeModel = state.models.find((model) => model.model_group === state.activeModel.model_group) || state.models[0];
  }
  renderModels();
  renderActiveModel();
  await renderExamples();
}

function renderDetections(detections) {
  const body = el("detectionsBody");
  body.innerHTML = "";
  if (!detections.length) {
    body.innerHTML = `<tr><td colspan="2">No detections</td></tr>`;
    return;
  }
  detections.forEach((det) => {
    const row = document.createElement("tr");
    row.innerHTML = `<td>${det.class_name}</td><td>${fmt(det.confidence)}</td>`;
    body.appendChild(row);
  });
}

async function handlePredict(event) {
  event.preventDefault();
  if (!state.activeModel) return;
  const file = el("fileInput").files[0];
  if (!file) {
    renderDetections([]);
    el("resultJson").textContent = JSON.stringify({ error: "Choose an image first" }, null, 2);
    return;
  }
  const form = new FormData();
  form.append("file", file);
  form.append("model_group", state.activeModel.model_group);
  form.append("backend", el("backendSelect").value);
  if (el("classFilter").value.trim()) form.append("classes", el("classFilter").value.trim());
  if (el("confInput").value.trim()) form.append("conf", el("confInput").value.trim());

  el("predictButton").disabled = true;
  el("predictButton").textContent = "Running";
  try {
    const response = await fetch("/api/model-demo/predict", { method: "POST", body: form });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || response.statusText);
    const image = el("resultImage");
    image.src = `${data.annotated_url}?t=${Date.now()}`;
    image.style.display = "block";
    renderDetections(data.detections || []);
    el("resultJson").textContent = JSON.stringify(data, null, 2);
  } catch (error) {
    renderDetections([]);
    el("resultJson").textContent = JSON.stringify({ error: error.message }, null, 2);
  } finally {
    el("predictButton").disabled = false;
    el("predictButton").textContent = "Run detection";
  }
}

el("refreshButton").addEventListener("click", loadModels);
el("backendSelect").addEventListener("change", () => {
  el("backendLabel").textContent = el("backendSelect").value.toUpperCase();
});
el("fileInput").addEventListener("change", () => {
  const file = el("fileInput").files[0];
  el("fileName").textContent = file ? file.name : "Choose image";
});
el("predictForm").addEventListener("submit", handlePredict);

loadModels().catch((error) => {
  setStatus("offline", "error");
  el("modelList").innerHTML = `<div class="empty-state">${error.message}</div>`;
});
