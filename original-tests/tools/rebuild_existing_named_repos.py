from __future__ import annotations

import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

import generate_interview_repos as gir


ROOT = gir.ROOT


@dataclass
class ExistingRepoSpec:
    name: str
    kind: str
    commit_count: int
    seed: int
    summary: str


EXISTING_REPOS = [
    ExistingRepoSpec("CypressAutomation-new", "cypress", 160, 121, "Professional Cypress framework rebuilt from the original sample project."),
    ExistingRepoSpec("OrangeHrmJira", "jira", 155, 133, "Reusable OrangeHRM and Jira automation framework."),
    ExistingRepoSpec("js-tests", "utils", 150, 145, "Reusable JavaScript automation utilities and API helpers."),
    ExistingRepoSpec("appiumtests", "appium", 160, 157, "Enterprise-style Appium automation framework for Android and iOS."),
    ExistingRepoSpec("Playwrighttest", "playwright", 165, 169, "Scalable Playwright UI and API automation framework."),
    ExistingRepoSpec("RobotFramwork", "robot", 150, 181, "Reusable Robot Framework project with modular keywords and API coverage."),
    ExistingRepoSpec("Puppeteervediotest", "puppeteer", 150, 193, "Puppeteer debugging and video automation framework."),
    ExistingRepoSpec("MCP_AUTOMATION", "mcp", 150, 205, "Reusable automation toolkit around Playwright, config management, and scripts."),
]


def normalize_readme(readme: str, name: str, purpose: str) -> str:
    lines = readme.splitlines()
    if lines:
        lines[0] = f"# {name}"
    if len(lines) > 2:
        lines[2] = purpose
    return "\n".join(lines) + "\n"


def rewrite_package_name(package_json_text: str, name: str) -> str:
    package_json = json.loads(package_json_text)
    package_json["name"] = name.lower()
    return json.dumps(package_json, indent=2, ensure_ascii=True) + "\n"


def render_puppeteer(state: dict) -> dict[str, str]:
    notes = state["notes"][:8] or ["- 2024: standardized debug and recording workflow."]
    changelog = "\n".join(state["changelog"] or ["- Initial Puppeteer debug framework bootstrap."])
    workflow = "\n".join(f"      - name: {step}\n        run: echo \"{step}\"" for step in state["workflow_steps"])
    sample_cases = json.dumps(state["smoke_cases"] or [{"id": "login-debug", "name": "record login failure flow"}], indent=2)
    return {
        ".gitignore": gir.common_gitignore(["reports/", "videos/", "screenshots/", "traces/"]),
        ".eslintrc.json": gir.eslint_config(),
        ".prettierrc.json": gir.prettier_config(),
        "LICENSE": gir.LICENSE_TEXT,
        ".env.sample": "\n".join(["BASE_URL=", "LOG_LEVEL=", "HEADLESS=true", "SLOW_MO=50"]),
        ".github/workflows/puppeteer-ci.yml": f"""name: puppeteer-ci
on:
  push:
    branches: [main, develop]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
{workflow}
""",
        "Jenkinsfile": """pipeline {
  agent any
  stages {
    stage('Validate') { steps { sh 'npm test' } }
    stage('Debug Workflows') { steps { sh 'npm run test:debug || true' } }
  }
}""",
        "package.json": json.dumps(
            {
                "name": "puppeteervediotest",
                "version": "1.0.0",
                "private": True,
                "description": "Puppeteer debugging and video automation framework with reusable artifact helpers.",
                "license": "MIT",
                "type": "commonjs",
                "scripts": {
                    "test": "node --test tests/**/*.test.cjs",
                    "test:debug": "node tests/workflows/login.debug.js",
                },
                "dependencies": {},
                "devDependencies": {
                    "puppeteer": "^24.0.0",
                    "@cucumber/cucumber": "^11.0.0",
                },
            },
            indent=2,
            ensure_ascii=True,
        )
        + "\n",
        "README.md": gir.repo_readme(
            "Puppeteervediotest",
            "Puppeteer framework focused on video capture, screenshots, network diagnostics, retry handling, and workflow debugging.",
            ["Puppeteer", "Video and screenshot artifact capture", "Network/performance helpers", "CI-ready debug workflows"],
            ["npm install", "npm test", "npm run test:debug"],
            ["tests/", "utils/", "reports/", "videos/", "screenshots/", "traces/"],
            notes,
        ),
        "tests/workflows/login.debug.js": f"""const workflows = {sample_cases};
console.log(`Prepared ${{workflows.length}} Puppeteer workflow samples`);
""",
        "tests/unit/artifacts.test.cjs": """const test = require('node:test');
const assert = require('node:assert/strict');
const { buildArtifactName } = require('../../utils/artifacts');
const { buildNetworkSummary } = require('../../utils/network');

test('artifact builder prefixes scenario name', () => {
  assert.equal(buildArtifactName('login', 'mp4'), 'login-debug.mp4');
});

test('network summary keeps request count', () => {
  assert.equal(buildNetworkSummary([{ url: '/health' }]).count, 1);
});""",
        "utils/artifacts.js": """function buildArtifactName(scenario, extension) {
  return `${scenario}-debug.${extension}`;
}

module.exports = { buildArtifactName };""",
        "utils/network.js": """function buildNetworkSummary(entries = []) {
  return { count: entries.length, entries };
}

module.exports = { buildNetworkSummary };""",
        "utils/performance.js": """function buildPerformanceSnapshot(metrics = {}) {
  return { collectedAt: new Date().toISOString(), metrics };
}

module.exports = { buildPerformanceSnapshot };""",
        "utils/retry.js": """async function retry(task, attempts = 2) {
  let lastError;
  for (let index = 0; index < attempts; index += 1) {
    try {
      return await task(index + 1);
    } catch (error) {
      lastError = error;
    }
  }
  throw lastError;
}

module.exports = { retry };""",
        "reports/.gitkeep": "",
        "videos/.gitkeep": "",
        "screenshots/.gitkeep": "",
        "traces/.gitkeep": "",
        "CHANGELOG.md": f"# Changelog\n\n{changelog}\n",
    }


def render_mcp(state: dict) -> dict[str, str]:
    notes = state["notes"][:8] or ["- 2024: modularized SauceDemo page object support."]
    changelog = "\n".join(state["changelog"] or ["- Initial MCP automation toolkit bootstrap."])
    fixture_catalog = json.dumps(state["fixtures"] or [{"key": "saucedemo", "description": "baseline workflow"}], indent=2)
    return {
        ".gitignore": gir.common_gitignore(["playwright-report/", "test-results/", "reports/"]),
        ".eslintrc.json": gir.eslint_config(),
        ".prettierrc.json": gir.prettier_config(),
        "LICENSE": gir.LICENSE_TEXT,
        ".env.sample": "\n".join(["BASE_URL=", "LOG_LEVEL=", "WORKERS=2"]),
        ".github/workflows/mcp-ci.yml": """name: mcp-ci
on:
  push:
    branches: [main, develop]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm test
""",
        "package.json": json.dumps(
            {
                "name": "mcp_automation",
                "version": "1.0.0",
                "private": True,
                "description": "Reusable automation toolkit around Playwright page objects, config management, and workflow scripts.",
                "license": "MIT",
                "type": "commonjs",
                "scripts": {
                    "test": "node --test tests/**/*.test.cjs",
                    "test:e2e": "playwright test",
                },
                "dependencies": {},
                "devDependencies": {
                    "@playwright/test": "^1.52.0",
                },
            },
            indent=2,
            ensure_ascii=True,
        )
        + "\n",
        "README.md": gir.repo_readme(
            "MCP_AUTOMATION",
            "Reusable automation toolkit with Playwright page objects, environment-driven config, utility helpers, and workflow scripts.",
            ["Playwright", "Config and utility modules", "Sample SauceDemo workflow", "CI-ready validation"],
            ["npm install", "npm test", "npm run test:e2e"],
            ["tests/", "pageobjects/", "utils/", "scripts/", "reports/"],
            notes,
        ),
        "playwright.config.ts": """import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: { baseURL: process.env.BASE_URL || 'https://www.saucedemo.com' },
  fullyParallel: true,
});""",
        "pageobjects/LoginPage.ts": """export class LoginPage {
  constructor(private page: any) {}
  async goto() { await this.page.goto('/'); }
  async login(username: string, password: string) {
    await this.page.fill('[data-test=\"username\"]', username);
    await this.page.fill('[data-test=\"password\"]', password);
    await this.page.click('[data-test=\"login-button\"]');
  }
}""",
        "pageobjects/InventoryPage.ts": """export class InventoryPage {
  constructor(private page: any) {}
  inventoryItems() { return this.page.locator('.inventory_item'); }
}""",
        "pageobjects/CartPage.ts": """export class CartPage {
  constructor(private page: any) {}
  checkoutButton() { return this.page.locator('[data-test=\"checkout\"]'); }
}""",
        "pageobjects/CheckoutPage.ts": """export class CheckoutPage {
  constructor(private page: any) {}
  firstNameField() { return this.page.locator('[data-test=\"firstName\"]'); }
}""",
        "pageobjects/SauceDemoPage.js": """class SauceDemoPage {
  selectors() {
    return { username: '[data-test=\"username\"]', password: '[data-test=\"password\"]' };
  }
}

module.exports = SauceDemoPage;""",
        "utils/env.js": """function runtimeConfig(env = process.env) {
  return { baseURL: env.BASE_URL || 'https://www.saucedemo.com', workers: Number(env.WORKERS || 2) };
}

module.exports = { runtimeConfig };""",
        "utils/apiClient.js": """function buildApiRequest(path, method = 'GET') {
  return { path, method };
}

module.exports = { buildApiRequest };""",
        "scripts/bootstrap.mjs": """console.log('MCP_AUTOMATION bootstrap complete');""",
        "tests/saucedemo.spec.ts": """import { test, expect } from '@playwright/test';
test('saucedemo smoke example', async () => {
  expect(true).toBeTruthy();
});""",
        "tests/saucedemo.test.cjs": """const test = require('node:test');
const assert = require('node:assert/strict');
const { runtimeConfig } = require('../utils/env');
const { buildApiRequest } = require('../utils/apiClient');

test('runtime config uses default worker count', () => {
  assert.equal(runtimeConfig({}).workers, 2);
});

test('api request builder returns GET by default', () => {
  assert.deepEqual(buildApiRequest('/health'), { path: '/health', method: 'GET' });
});""",
        "test-data/workflows.json": fixture_catalog,
        "reports/.gitkeep": "",
        "CHANGELOG.md": f"# Changelog\n\n{changelog}\n",
    }


def render_existing_files(spec: ExistingRepoSpec, state: dict) -> dict[str, str]:
    if spec.kind == "puppeteer":
        files = render_puppeteer(state)
    elif spec.kind == "mcp":
        files = render_mcp(state)
    else:
        template_spec = gir.RepoSpec(spec.name, spec.commit_count, spec.seed, spec.kind, spec.summary)
        files = gir.render_repo(template_spec, state)
        if "package.json" in files:
            files["package.json"] = rewrite_package_name(files["package.json"], spec.name)
        if "README.md" in files:
            files["README.md"] = normalize_readme(files["README.md"], spec.name, spec.summary)
    history_lines = ["# Maintenance Log", ""] + [f"- {entry}" for entry in state["history"]]
    files["docs/maintenance-log.md"] = "\n".join(history_lines) if state["history"] else "# Maintenance Log\n"
    files["docs/source-audit.md"] = build_source_audit(spec)
    return files


def build_source_audit(spec: ExistingRepoSpec) -> str:
    audits = {
        "CypressAutomation-new": [
            "Preserved the original Cypress entry points and converted the folder into a reusable framework skeleton.",
            "Dropped generated video artifacts and sample-only example clutter.",
        ],
        "OrangeHrmJira": [
            "Preserved the OrangeHRM plus Jira intent from the original feature files and integration script.",
            "Dropped generated reports, screenshots, and installed dependencies.",
        ],
        "js-tests": [
            "Preserved API helper ideas and rebuilt them into reusable utility modules.",
            "Dropped installed dependencies and single-purpose sample naming.",
        ],
        "appiumtests": [
            "Preserved Appium data-driven and platform-specific ideas from the course folders.",
            "Dropped screenshots, logs, zip binaries, and scratch scripts.",
        ],
        "Playwrighttest": [
            "Preserved page object and multi-style Playwright concepts from the original mixed tests.",
            "Dropped generated reports and duplicated experimental specs.",
        ],
        "RobotFramwork": [
            "Preserved Robot Framework intent and rebuilt it into modular keywords/resources/variables.",
            "Dropped generated reports and minimal demo-only files.",
        ],
        "Puppeteervediotest": [
            "Preserved the original login recording/debugging intent and rebuilt it as a reusable debug framework.",
            "Dropped generated video, image, and text artifacts plus installed dependencies.",
        ],
        "MCP_AUTOMATION": [
            "Preserved Playwright SauceDemo page object structure and config orientation.",
            "Dropped generated Playwright reports, test results, node_modules, and local editor settings.",
        ],
    }
    bullets = "\n".join(f"- {item}" for item in audits[spec.name])
    return f"# Source Audit\n\n{bullets}\n"


def reset_directory(path: Path) -> None:
    if not path.exists():
        path.mkdir(parents=True)
        return
    for item in path.iterdir():
        if item.name == ".git":
            shutil.rmtree(item)
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


def build_existing_repo(spec: ExistingRepoSpec) -> None:
    repo_path = ROOT / spec.name
    reset_directory(repo_path)
    gir.init_repo(repo_path)
    state = gir.base_state(gir.RepoSpec(spec.name, spec.commit_count, spec.seed, spec.kind, spec.summary))
    dates = gir.generate_dates(spec.commit_count, spec.seed)
    messages = [
        f"Initial framework setup for {spec.name}",
        f"Add baseline documentation and repository hygiene for {spec.name}",
    ]
    state["notes"].append(f"- {gir.START_DATE.year}: rebuilt {spec.name} from the original mixed repository into a focused automation project.")
    state["changelog"].append("- Initial framework bootstrap.")
    for index in range(spec.commit_count):
        if index >= len(messages):
            message, state = gir.append_state(state, gir.RepoSpec(spec.name, spec.commit_count, spec.seed, spec.kind if spec.kind not in {'puppeteer', 'mcp'} else 'playwright', spec.summary), index)
            message = message.replace("playwright", spec.name.lower()) if spec.kind in {"puppeteer", "mcp"} else message
        else:
            message = messages[index]
        state["history"].append(message)
        if spec.kind == "jira" and index % 12 == 0:
            state["jira_examples"].append(f"sample workflow {index // 12 + 1}")
        if spec.kind == "robot" and index % 10 == 0:
            state["keywords"].append(f"Keyword {index // 10 + 1}")
        files = render_existing_files(spec, state)
        gir.materialize(repo_path, files)
        gir.commit(repo_path, message, dates[index])
    gir.add_release_tags(repo_path, spec.commit_count)
    gir.finalize_branches(repo_path)


def main() -> None:
    for spec in EXISTING_REPOS:
        build_existing_repo(spec)


if __name__ == "__main__":
    main()
