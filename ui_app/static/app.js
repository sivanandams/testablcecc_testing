const els = {
  projectState: document.querySelector("#project-state"),
  projectRoot: document.querySelector("#project-root"),
  scenarioCount: document.querySelector("#scenario-count"),
  generatedCount: document.querySelector("#generated-count"),
  mappedCount: document.querySelector("#mapped-count"),
  finalStatus: document.querySelector("#final-status"),
  lastRun: document.querySelector("#last-run"),
  reportsRoot: document.querySelector("#reports-root"),
  runLog: document.querySelector("#run-log"),
  scenarioTable: document.querySelector("#scenario-table"),
  scenarioValidation: document.querySelector("#scenario-validation"),
  selfTestSummary: document.querySelector("#self-test-summary"),
  selfTestList: document.querySelector("#self-test-list"),
  reportPath: document.querySelector("#report-path"),
  reportPreview: document.querySelector("#report-preview"),
  refreshButton: document.querySelector("#refresh-button"),
  codegenTemplateUpload: document.querySelector("#codegen-template-upload"),
  actionButtons: Array.from(document.querySelectorAll("[data-action]")),
};

function setBusy(isBusy) {
  els.actionButtons.forEach((button) => {
    button.disabled = isBusy;
  });
  els.refreshButton.disabled = isBusy;
}

function log(message) {
  const timestamp = new Date().toLocaleTimeString();
  els.runLog.textContent = `[${timestamp}] ${message}`;
  els.lastRun.textContent = message;
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || `Request failed: ${response.status}`);
  }
  return data;
}

async function loadStatus() {
  const [status, scenarios, report] = await Promise.all([
    requestJson("/api/status"),
    requestJson("/api/scenarios"),
    requestJson("/api/report"),
  ]);
  renderStatus(status);
  renderScenarios(scenarios.scenarios);
  renderReport(report);
}

function renderStatus(status) {
  const errors = status.scenarioValidationErrors || [];
  const summary = status.summary;

  els.projectState.textContent = errors.length ? "Scenario issues found" : "Ready";
  els.projectRoot.textContent = status.projectRoot;
  els.scenarioCount.textContent = status.scenarioCount;
  els.generatedCount.textContent = status.generatedRepoCount;
  els.mappedCount.textContent = status.mappedReportCount;

  const final = summary?.status || "Not run";
  els.finalStatus.textContent = final;
  els.finalStatus.className = "";
  if (final === "PASS") {
    els.finalStatus.classList.add("pass");
  }
  if (final === "FAIL") {
    els.finalStatus.classList.add("fail");
  }

  if (summary) {
    els.lastRun.textContent = `${summary.total} scenarios: ${summary.passed} passed, ${summary.failed} failed, ${summary.skipped} skipped`;
  }

  els.scenarioValidation.textContent = errors.length ? `${errors.length} schema issues` : "Scenario files valid";
  els.scenarioValidation.className = errors.length ? "text-fail" : "text-pass";
  const templateValidation = status.codegenTemplateValidation;
  if (templateValidation?.valid) {
    els.scenarioValidation.textContent = `Template valid: ${templateValidation.metric_count} metrics`;
    els.scenarioValidation.className = "text-pass";
  } else if (templateValidation) {
    els.scenarioValidation.textContent = `Template invalid: ${templateValidation.errors.length} issues`;
    els.scenarioValidation.className = "text-fail";
  }
}

function renderScenarios(scenarios) {
  els.scenarioTable.innerHTML = "";
  for (const scenario of scenarios) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>
        <strong>${escapeHtml(scenario.title)}</strong>
        <div><code>${escapeHtml(scenario.id)}</code></div>
        <div class="tag-list">${escapeHtml((scenario.tags || []).join(", "))}</div>
      </td>
      <td>${escapeHtml(scenario.language)}</td>
      <td>${escapeHtml(scenario.classification)}</td>
      <td><code>${escapeHtml(scenario.generatedPath)}</code></td>
    `;
    els.scenarioTable.appendChild(row);
  }
}


function renderSelfTestEvidence(result) {
  const reports = result.reports || [];
  els.selfTestSummary.textContent = `${result.total} repos checked: ${result.passed} passed, ${result.failed} failed`;
  els.selfTestSummary.className = result.failed ? "text-fail" : "text-pass";
  els.selfTestList.innerHTML = "";

  for (const report of reports) {
    const card = document.createElement("article");
    card.className = `evidence-card ${report.status === "PASS" ? "pass" : "fail"}`;
    const repoName = report.repo_path.split(/[\\/]/).pop();
    const checks = (report.checks || []).map(renderCommandCheck).join("");
    card.innerHTML = `
      <div class="evidence-header">
        <div>
          <strong>${escapeHtml(repoName)}</strong>
          <code>${escapeHtml(report.repo_path)}</code>
        </div>
        <span class="status-pill ${report.status === "PASS" ? "pass" : "fail"}">${escapeHtml(report.status)}</span>
      </div>
      <div class="check-list">${checks || "<p>No checks were run.</p>"}</div>
    `;
    els.selfTestList.appendChild(card);
  }
}

function renderCommandCheck(check) {
  const status = check.exit_code === 0 ? "PASS" : "FAIL";
  const output = previewText(check.stdout || check.stderr || "No command output.");
  return `
    <details class="command-check" ${status !== "PASS" ? "open" : ""}>
      <summary>
        <span>${escapeHtml(check.name)}</span>
        <span class="check-meta">exit ${check.exit_code} ? ${check.duration_seconds}s ? ${status}</span>
      </summary>
      <div class="command-line"><code>${escapeHtml((check.command || []).join(" "))}</code></div>
      <pre>${escapeHtml(output)}</pre>
    </details>
  `;
}

function previewText(value) {
  const text = String(value || "").trim();
  if (text.length <= 1200) {
    return text;
  }
  return `${text.slice(0, 1200)}\n... output truncated ...`;
}

function renderReport(report) {
  els.reportPath.textContent = report.path || "";
  els.reportPreview.textContent = report.exists ? report.content : "No report rendered yet.";
}


async function uploadCodegenTemplate(file) {
  if (!file) {
    return;
  }
  if (!file.name.toLowerCase().endsWith(".xlsx")) {
    log("Please select an .xlsx file that follows template_codegen/template.xlsx");
    return;
  }

  const formData = new FormData();
  formData.append("templateFile", file);

  setBusy(true);
  log(`Uploading ${file.name}`);
  try {
    const response = await fetch("/api/upload-codegen-template", {
      method: "POST",
      body: formData,
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.error || `Upload failed: ${response.status}`);
    }
    const validation = result.validation;
    if (validation?.valid) {
      log(`Uploaded ${result.filename}. Template valid: ${validation.metric_count} metrics. Generated ${result.generatedScenarioCount} scenario files and ${result.generatedRepoCount} repos.`);
    } else {
      const issues = (validation?.errors || []).slice(0, 4).join("; ");
      log(`Uploaded ${result.filename}, but template validation failed. ${issues}`);
    }
    await loadStatus();
  } catch (error) {
    log(error.message);
  } finally {
    setBusy(false);
    els.codegenTemplateUpload.value = "";
  }
}
async function runAction(action) {
  if (action === "generate") {
    els.codegenTemplateUpload.click();
    return;
  }

  const reportsRoot = els.reportsRoot.value.trim() || "reports/testable";
  const labels = {
    generate: "Generating code repositories",
    "self-test": "Running generated repo self-tests",
    discover: "Discovering testable.cc reports",
    validate: "Running validation comparator",
  };

  setBusy(true);
  log(labels[action]);
  try {
    const payload = action === "generate" || action === "self-test" ? {} : { reportsRoot, noGenerate: action === "validate" };
    const result = await requestJson(`/api/${action}`, {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (action === "generate") {
      log(`Generated ${result.generatedCount} repositories`);
    } else if (action === "self-test") {
      log(`Self-test complete: ${result.passed} passed, ${result.failed} failed`);
      renderSelfTestEvidence(result);
    } else if (action === "discover") {
      log(`Mapped ${result.mappedReportCount} testable.cc reports`);
    } else {
      const summary = result.report;
      log(`Validation ${summary.status}: ${summary.passed} passed, ${summary.failed} failed, ${summary.skipped} skipped`);
    }

    await loadStatus();
  } catch (error) {
    log(error.message);
  } finally {
    setBusy(false);
  }
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

els.refreshButton.addEventListener("click", async () => {
  setBusy(true);
  try {
    await loadStatus();
    log("Status refreshed");
  } catch (error) {
    log(error.message);
  } finally {
    setBusy(false);
  }
});

els.actionButtons.forEach((button) => {
  button.addEventListener("click", () => runAction(button.dataset.action));
});

els.codegenTemplateUpload.addEventListener("change", () => {
  uploadCodegenTemplate(els.codegenTemplateUpload.files[0]);
});

loadStatus().catch((error) => log(error.message));






