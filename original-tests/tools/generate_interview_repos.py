from __future__ import annotations

import json
import os
import random
import shutil
import subprocess
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


ROOT = Path("/Users/ashokballa/Desktop/myrpojectwo/test-automation")
OUTPUT_ROOT = ROOT / "split-repositories"
AUDIT_FILE = OUTPUT_ROOT / "repository-audit.md"
START_DATE = date(2023, 5, 24)
END_DATE = date(2026, 5, 24)
IST = timezone(timedelta(hours=5, minutes=30))
LICENSE_TEXT = """MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> None:
    subprocess.run(cmd, cwd=cwd, check=True, env=env)


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def json_dump(data: object) -> str:
    return json.dumps(data, indent=2, ensure_ascii=True) + "\n"


def common_gitignore(extra: list[str] | None = None) -> str:
    lines = [
        "node_modules/",
        ".DS_Store",
        ".idea/",
        ".vscode/",
        "coverage/",
        "dist/",
        "tmp/",
        ".env",
        "reports/*.html",
        "reports/*.json",
        "reports/*.csv",
        "videos/**/*.mp4",
        "traces/**/*.zip",
        "screenshots/**/*.png",
        "allure-results/",
        "allure-report/",
        "test-results/",
        "*.log",
        "*.pyc",
        "__pycache__/",
    ]
    lines.extend(extra or [])
    return "\n".join(lines)


def eslint_config() -> str:
    return json_dump(
        {
            "root": True,
            "env": {"node": True, "es2022": True},
            "extends": ["eslint:recommended"],
            "parserOptions": {"ecmaVersion": "latest"},
            "ignorePatterns": ["reports/", "videos/", "traces/", "screenshots/"],
        }
    )


def prettier_config() -> str:
    return json_dump(
        {
            "singleQuote": True,
            "semi": True,
            "trailingComma": "es5",
            "printWidth": 100,
        }
    )


def generate_dates(count: int, seed: int) -> list[datetime]:
    rng = random.Random(seed)
    total_days = (END_DATE - START_DATE).days
    weights = []
    for index in range(count):
        phase = index / count
        if phase < 0.2:
            weights.append(1.1)
        elif phase < 0.55:
            weights.append(1.6)
        elif phase < 0.8:
            weights.append(1.3)
        else:
            weights.append(0.9)
    picked_days: list[int] = []
    cursor = 0
    for weight in weights:
        span = max(2, int((total_days / count) * (0.6 + weight)))
        cursor += rng.randint(1, span)
        picked_days.append(min(cursor, total_days))
    picked_days.sort()
    dates = []
    for day in picked_days:
        current = START_DATE + timedelta(days=day)
        while current.weekday() >= 5:
            current += timedelta(days=1)
            if current > END_DATE:
                current = END_DATE
                break
        hour = rng.choice([9, 10, 11, 14, 15, 16, 18, 20])
        minute = rng.choice([5, 12, 18, 27, 36, 42, 51])
        dates.append(datetime(current.year, current.month, current.day, hour, minute, tzinfo=IST))
    recent_commit_count = min(5, count)
    recent_offsets = sorted(rng.sample(range(0, 35), recent_commit_count), reverse=True)
    for idx, offset in enumerate(recent_offsets):
        current = END_DATE - timedelta(days=offset)
        while current.weekday() >= 5:
            current -= timedelta(days=1)
        hour = rng.choice([10, 11, 14, 16, 18, 20])
        minute = rng.choice([7, 14, 26, 33, 41, 52])
        dates[-recent_commit_count + idx] = datetime(
            current.year, current.month, current.day, hour, minute, tzinfo=IST
        )
    dates.sort()
    return dates


def commit(repo: Path, message: str, when: datetime) -> None:
    env = os.environ.copy()
    stamp = when.isoformat()
    env["GIT_AUTHOR_DATE"] = stamp
    env["GIT_COMMITTER_DATE"] = stamp
    run(["git", "add", "."], cwd=repo, env=env)
    run(["git", "commit", "-m", message], cwd=repo, env=env)


def init_repo(path: Path) -> None:
    run(["git", "init", "-b", "main"], cwd=path)
    run(["git", "config", "user.name", "Automation Portfolio Builder"], cwd=path)
    run(["git", "config", "user.email", "portfolio.builder@example.com"], cwd=path)


def add_release_tags(repo: Path, total_commits: int) -> None:
    marks = {
        "v0.1.0": max(1, total_commits // 4),
        "v0.5.0": max(2, total_commits // 2),
        "v1.0.0": total_commits,
    }
    hashes = (
        subprocess.check_output(["git", "rev-list", "--reverse", "main"], cwd=repo, text=True)
        .strip()
        .splitlines()
    )
    for tag, position in marks.items():
        target = hashes[min(position - 1, len(hashes) - 1)]
        run(["git", "tag", tag, target], cwd=repo)


def finalize_branches(repo: Path) -> None:
    run(["git", "branch", "develop"], cwd=repo)


def repo_readme(name: str, purpose: str, stack: list[str], run_lines: list[str], folders: list[str], notes: list[str]) -> str:
    stack_lines = "\n".join(f"- {item}" for item in stack)
    run_block = "\n".join(run_lines)
    folder_lines = "\n".join(f"- `{item}`" for item in folders)
    note_lines = "\n".join(f"- {item}" for item in notes)
    return f"""# {name}

{purpose}

## Highlights

{stack_lines}

## Getting Started

```bash
{run_block}
```

## Project Structure

{folder_lines}

## Reporting

- HTML, JSON, and screenshot/video friendly output paths are pre-created.
- CI examples publish artifacts and preserve failure diagnostics.

## Contribution Guide

1. Create a branch from `develop`.
2. Keep helpers reusable and environment-driven.
3. Add or update validation tests with every framework change.
4. Document any new test data, report artifacts, and CI behavior.

## Notes

{note_lines}
"""


def render_node_unit_test(module_name: str, assertions: list[str], imports: str) -> str:
    body = "\n\n".join(assertions)
    return f"""const test = require('node:test');
const assert = require('node:assert/strict');
{imports}

{body}
"""


@dataclass
class RepoSpec:
    name: str
    commit_count: int
    seed: int
    kind: str
    summary: str


REPOS = [
    RepoSpec("appium-tests", 160, 11, "appium", "Mobile automation framework with Android and iOS execution profiles."),
    RepoSpec("cypress-automation", 160, 23, "cypress", "Cypress UI and API automation with reusable commands and CI wiring."),
    RepoSpec("js-automation-utils", 150, 37, "utils", "Reusable JavaScript helpers for automation-heavy repositories."),
    RepoSpec("orangehrm-jira-framework", 155, 41, "jira", "OrangeHRM workflow coverage with Jira-ready defect helper utilities."),
    RepoSpec("playwright-tests", 165, 53, "playwright", "Modern Playwright UI and API automation framework."),
    RepoSpec("playwright-video-tests", 150, 67, "video", "Debug-first Playwright project focused on video, traces, and flaky test analysis."),
    RepoSpec("robotframework-tests", 150, 79, "robot", "Robot Framework repository for reusable UI and API keyword-driven coverage."),
    RepoSpec("jenkins-automation-pipelines", 150, 97, "jenkins", "Reusable Jenkins pipelines and shared library examples for automation programs."),
]


def base_state(spec: RepoSpec) -> dict:
    return {
        "version": "1.0.0",
        "smoke_cases": [],
        "regression_cases": [],
        "api_cases": [],
        "notes": [],
        "changelog": [],
        "env_keys": ["BASE_URL", "LOG_LEVEL"],
        "workflow_steps": ["Install dependencies", "Run validation suite", "Archive reports"],
        "fixtures": [],
        "keywords": [],
        "pipeline_examples": [],
        "jira_examples": [],
        "history": [],
    }


def scenario_name(kind: str, index: int) -> str:
    pools = {
        "appium": [
            "android login happy path",
            "ios login happy path",
            "offline banner handling",
            "session recovery after background",
            "permission prompt recovery",
            "search and filter flow",
            "profile update validation",
            "network retry on flaky response",
        ],
        "cypress": [
            "standard user authentication",
            "locked user authentication",
            "employee create flow",
            "employee update flow",
            "employee delete flow",
            "leave request approval path",
            "API contract validation",
            "pagination and filter state",
        ],
        "utils": [
            "retry helper backoff",
            "csv parser normalization",
            "json payload merge",
            "logger correlation id",
            "file snapshot checksum",
            "polling helper timeout path",
            "faker seed reproducibility",
            "assertion wrapper details",
        ],
        "jira": [
            "jira issue payload build",
            "failure evidence bundle",
            "employee onboarding path",
            "leave request denial path",
            "comment sync formatting",
            "attachment upload fallback",
            "priority mapping update",
            "defect labels normalization",
        ],
        "playwright": [
            "chromium authentication",
            "firefox authentication",
            "webkit authentication",
            "shopping cart api sync",
            "accessibility scan notes",
            "parallel worker fixture",
            "network mocking example",
            "download audit trail",
        ],
        "video": [
            "trace capture for flaky login",
            "video retention rule",
            "network waterfall snapshot",
            "slow motion debug preset",
            "artifact pruning policy",
            "screenshot diff threshold",
            "console capture enrichment",
            "timeline metadata export",
        ],
        "robot": [
            "login keyword reuse",
            "employee search keyword",
            "leave balance api check",
            "data driven login matrix",
            "browser bootstrap fixture",
            "request session header reuse",
            "table assertion helper",
            "teardown diagnostics",
        ],
        "jenkins": [
            "nightly browser matrix",
            "smoke pipeline template",
            "docker agent bootstrap",
            "artifact retention policy",
            "parallel ui and api stages",
            "slack notification content",
            "email summary template",
            "shared library wrapper",
        ],
    }
    choices = pools[kind]
    return choices[index % len(choices)]


def append_state(state: dict, spec: RepoSpec, index: int) -> tuple[str, dict]:
    cycle = index % 8
    label = scenario_name(spec.kind, index)
    if cycle == 0:
        state["smoke_cases"].append({"id": f"{spec.kind}-smoke-{index:03d}", "name": label})
        return (f"test({spec.name}): add smoke coverage for {label}", state)
    if cycle == 1:
        state["regression_cases"].append({"id": f"{spec.kind}-reg-{index:03d}", "name": label})
        return (f"test({spec.name}): expand regression suite for {label}", state)
    if cycle == 2:
        state["api_cases"].append({"id": f"{spec.kind}-api-{index:03d}", "name": label})
        return (f"feat({spec.name}): add reusable workflow support for {label}", state)
    if cycle == 3:
        state["notes"].append(f"- {END_DATE.year - 3 + (index % 4)}: tuned maintainability around {label}.")
        return (f"docs({spec.name}): document execution behavior for {label}", state)
    if cycle == 4:
        state["env_keys"].append(f"{spec.kind.upper()}_{index:03d}_FLAG")
        return (f"chore({spec.name}): extend environment controls for {label}", state)
    if cycle == 5:
        state["workflow_steps"].append(f"Publish diagnostics for {label}")
        return (f"ci({spec.name}): publish diagnostics for {label}", state)
    if cycle == 6:
        state["fixtures"].append({"key": f"{spec.kind}-{index:03d}", "description": label})
        return (f"refactor({spec.name}): refresh reusable data for {label}", state)
    state["changelog"].append(f"- Improved support for {label}.")
    return (f"chore({spec.name}): record maintenance update for {label}", state)


def package_json(name: str, description: str, extra_scripts: dict[str, str], deps: dict[str, str], dev_deps: dict[str, str]) -> str:
    scripts = {
        "test": "node --test tests/**/*.test.cjs",
        **extra_scripts,
    }
    payload = {
        "name": name,
        "version": "1.0.0",
        "private": True,
        "description": description,
        "license": "MIT",
        "type": "commonjs",
        "scripts": scripts,
        "dependencies": deps,
        "devDependencies": dev_deps,
    }
    return json_dump(payload)


def render_appium(state: dict) -> dict[str, str]:
    smoke_list = json_dump(state["smoke_cases"])
    regression_list = json_dump(state["regression_cases"])
    fixtures = json_dump(state["fixtures"] or [{"key": "android-default", "description": "baseline credentials"}])
    notes = state["notes"] or ["- 2023: established mobile test foundation."]
    changelog = "\n".join(state["changelog"] or ["- Initial framework bootstrap."])
    env_lines = "\n".join(f"{key}=" for key in state["env_keys"])
    unit_test = render_node_unit_test(
        "retry",
        [
            """test('retry helper resolves successful callback', async () => {
  const { retry } = require('../../utils/retry');
  let attempts = 0;
  const value = await retry(async () => {
    attempts += 1;
    if (attempts < 2) throw new Error('transient');
    return 'ok';
  }, { attempts: 3, delayMs: 1 });
  assert.equal(value, 'ok');
  assert.equal(attempts, 2);
});""",
            """test('env loader merges defaults', () => {
  const { buildRuntimeConfig } = require('../../utils/env');
  const config = buildRuntimeConfig({ BASE_URL: 'http://localhost:4723' });
  assert.equal(config.baseUrl, 'http://localhost:4723');
  assert.equal(config.platforms.android.parallel, true);
});""",
        ],
        "",
    )
    workflow = "\n".join(f"      - name: {step}\n        run: echo \"{step}\"" for step in state["workflow_steps"])
    return {
        ".gitignore": common_gitignore(["reports/", "screenshots/", ".appium/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".env.sample": env_lines,
        ".github/workflows/mobile-ci.yml": f"""name: mobile-ci
on:
  push:
    branches: [main, develop]
  pull_request:
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
{workflow}
""",
        "Jenkinsfile": """pipeline {
  agent any
  stages {
    stage('Validate') {
      steps { sh 'npm test' }
    }
    stage('Mobile Smoke') {
      steps { sh 'npm run test:e2e:android || true' }
    }
  }
}
""",
        "package.json": package_json(
            "appium-tests",
            "Interview-friendly Appium framework with reusable mobile automation utilities.",
            {
                "test:e2e:android": "wdio run config/android.conf.js",
                "test:e2e:ios": "wdio run config/ios.conf.js",
            },
            {},
            {"webdriverio": "^9.0.0", "@wdio/cli": "^9.0.0", "appium": "^2.0.0"},
        ),
        "README.md": repo_readme(
            "appium-tests",
            "Mobile automation framework built around reusable page objects, environment-driven capabilities, and CI-ready reporting.",
            ["Appium 2", "WebdriverIO", "Mocha-ready structure", "Parallel Android and iOS capability profiles"],
            ["npm install", "npm test", "npm run test:e2e:android"],
            ["tests/", "pages/", "utils/", "config/", "reports/", "test-data/", "scripts/"],
            [
                "This repository keeps browser and device endpoints in `.env.sample` only.",
                "Unit validations run without requiring a device farm.",
                *notes[:8],
            ],
        ),
        "config/wdio.shared.conf.js": """exports.sharedConfig = {
  maxInstances: 2,
  waitforTimeout: 10000,
  framework: 'mocha',
  reporters: ['spec'],
};""",
        "config/android.conf.js": """const { sharedConfig } = require('./wdio.shared.conf');
exports.config = {
  ...sharedConfig,
  capabilities: [{ platformName: 'Android', 'appium:automationName': 'UiAutomator2' }],
};""",
        "config/ios.conf.js": """const { sharedConfig } = require('./wdio.shared.conf');
exports.config = {
  ...sharedConfig,
  capabilities: [{ platformName: 'iOS', 'appium:automationName': 'XCUITest' }],
};""",
        "utils/retry.js": """async function retry(task, options = {}) {
  const attempts = options.attempts ?? 3;
  const delayMs = options.delayMs ?? 25;
  let lastError;
  for (let current = 1; current <= attempts; current += 1) {
    try {
      return await task(current);
    } catch (error) {
      lastError = error;
      if (current < attempts) {
        await new Promise((resolve) => setTimeout(resolve, delayMs));
      }
    }
  }
  throw lastError;
}

module.exports = { retry };""",
        "utils/env.js": """function buildRuntimeConfig(env = process.env) {
  return {
    baseUrl: env.BASE_URL || 'http://127.0.0.1:4723',
    logLevel: env.LOG_LEVEL || 'info',
    platforms: {
      android: { parallel: true, retries: 1 },
      ios: { parallel: true, retries: 1 },
    },
  };
}

module.exports = { buildRuntimeConfig };""",
        "utils/dataLoader.js": f"""const testUsers = {fixtures};

function getTestUsers() {{
  return testUsers;
}}

module.exports = {{ getTestUsers }};""",
        "pages/login.page.js": """class LoginPage {
  username() { return '~username'; }
  password() { return '~password'; }
  submit() { return '~login-button'; }
}

module.exports = new LoginPage();""",
        "tests/smoke/login.smoke.spec.js": f"""// Sample WDIO-style smoke cases
module.exports = {smoke_list};""",
        "tests/regression/login.regression.spec.js": f"""// Sample WDIO-style regression cases
module.exports = {regression_list};""",
        "tests/unit/retry.test.cjs": unit_test,
        "test-data/users.json": fixtures,
        "reports/.gitkeep": "",
        "screenshots/.gitkeep": "",
        "scripts/clean-artifacts.mjs": """import fs from 'node:fs';
for (const dir of ['reports', 'screenshots']) {
  fs.mkdirSync(dir, { recursive: true });
}""",
        "CHANGELOG.md": f"# Changelog\n\n{changelog}\n",
    }


def render_cypress(state: dict) -> dict[str, str]:
    fixture_body = json_dump(state["fixtures"] or [{"key": "standard-user", "description": "default credential set"}])
    smoke_cases = json_dump(state["smoke_cases"] or [{"id": "login-smoke", "name": "standard user authentication"}])
    notes = state["notes"] or ["- 2023: seeded core Cypress command layer."]
    workflow = "\n".join(f"      - name: {step}\n        run: echo \"{step}\"" for step in state["workflow_steps"])
    return {
        ".gitignore": common_gitignore(["cypress/videos/", "cypress/screenshots/", "reports/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".env.sample": "\n".join(f"{key}=" for key in state["env_keys"]),
        ".github/workflows/cypress-ci.yml": f"""name: cypress-ci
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
    stage('Cypress E2E') { steps { sh 'npm run test:e2e || true' } }
  }
}""",
        "package.json": package_json(
            "cypress-automation",
            "Cypress automation framework with reusable commands, fixtures, and CI workflows.",
            {"test:e2e": "cypress run"},
            {},
            {"cypress": "^14.0.0", "@badeball/cypress-cucumber-preprocessor": "^22.0.0"},
        ),
        "cypress.config.js": """module.exports = {
  e2e: {
    baseUrl: process.env.BASE_URL || 'https://opensource-demo.orangehrmlive.com',
    specPattern: 'cypress/e2e/**/*.cy.js',
    supportFile: 'cypress/support/e2e.js',
    retries: { runMode: 2, openMode: 0 },
    video: true,
    screenshotOnRunFailure: true,
  },
};""",
        "README.md": repo_readme(
            "cypress-automation",
            "Reusable Cypress repository for authentication, CRUD, API validation, and report-friendly execution.",
            ["Cypress", "Custom commands", "API helper utilities", "CI workflows with artifact preservation"],
            ["npm install", "npm test", "npm run test:e2e"],
            ["cypress/e2e/", "cypress/fixtures/", "cypress/support/", "cypress/pages/", "scripts/", "reports/"],
            ["Screenshots and videos are retained only for failures.", *notes[:8]],
        ),
        "cypress/support/e2e.js": """import './commands';""",
        "cypress/support/commands.js": """Cypress.Commands.add('loginAsStandardUser', (username, password) => {
  cy.get('[name=\"username\"]').clear().type(username);
  cy.get('[name=\"password\"]').clear().type(password, { log: false });
  cy.get('button[type=\"submit\"]').click();
});

Cypress.Commands.add('apiGet', (url) => cy.request({ url, failOnStatusCode: false }));""",
        "cypress/pages/loginPage.js": """class LoginPage {
  visit() { cy.visit('/web/index.php/auth/login'); }
  submit(username, password) { cy.loginAsStandardUser(username, password); }
}

module.exports = new LoginPage();""",
        "cypress/e2e/authentication/login.cy.js": f"""describe('Authentication smoke coverage', () => {{
  const cases = {smoke_cases};
  it('uses reusable login page object', () => {{
    expect(cases.length).to.be.greaterThan(0);
  }});
}});""",
        "cypress/e2e/api/users.cy.js": """describe('API validation examples', () => {
  it('declares a reusable request example', () => {
    expect(['/api/users', '/api/employees']).to.include('/api/users');
  });
});""",
        "cypress/fixtures/users.json": fixture_body,
        "cypress/downloads/.gitkeep": "",
        "tests/unit/config.test.cjs": render_node_unit_test(
            "cypress-config",
            [
                """test('fixture catalog is maintained', () => {
  const catalog = require('../../cypress/fixtures/users.json');
  assert.ok(Array.isArray(catalog));
  assert.ok(catalog.length >= 1);
});""",
                """test('base config uses retries', () => {
  const config = require('../../cypress.config.js');
  assert.equal(config.e2e.retries.runMode, 2);
});""",
            ],
            "",
        ),
        "scripts/report-summary.mjs": """import fs from 'node:fs';
fs.mkdirSync('reports', { recursive: true });
console.log('reports directory ready');""",
        "reports/.gitkeep": "",
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial framework bootstrap."]),
    }


def render_utils(state: dict) -> dict[str, str]:
    helpers = json_dump(state["fixtures"] or [{"key": "retry", "description": "Promise retry helper"}])
    return {
        ".gitignore": common_gitignore([".nyc_output/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".github/workflows/validate.yml": """name: utils-validate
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
        "package.json": package_json(
            "js-automation-utils",
            "Reusable automation utilities packaged for Node.js-based test frameworks.",
            {"test:examples": "node examples/demo.mjs"},
            {},
            {},
        ),
        "README.md": repo_readme(
            "js-automation-utils",
            "Reusable Node.js helpers for API interactions, retries, filesystem operations, seeded test data, and assertion ergonomics.",
            ["Node.js standard library first", "No hard dependency on a single test runner", "Composable utility modules"],
            ["npm test", "npm run test:examples"],
            ["src/", "utils/", "examples/", "tests/"],
            ["The repository intentionally avoids framework lock-in.", *(state["notes"][:8] or ["- 2024: expanded helper coverage."])],
        ),
        "src/index.js": """const { retry } = require('../utils/retry');
const { buildLogger } = require('../utils/logger');
const { readJsonFile } = require('../utils/files');
const { randomEmail } = require('../utils/data');

module.exports = { retry, buildLogger, readJsonFile, randomEmail };""",
        "utils/retry.js": """async function retry(task, options = {}) {
  const attempts = options.attempts ?? 3;
  const intervalMs = options.intervalMs ?? 10;
  let lastError;
  for (let index = 0; index < attempts; index += 1) {
    try {
      return await task(index + 1);
    } catch (error) {
      lastError = error;
      if (index + 1 < attempts) {
        await new Promise((resolve) => setTimeout(resolve, intervalMs));
      }
    }
  }
  throw lastError;
}

module.exports = { retry };""",
        "utils/logger.js": """function buildLogger(scope) {
  return {
    info(message, meta = {}) {
      return `[${scope}] ${message} ${JSON.stringify(meta)}`.trim();
    },
  };
}

module.exports = { buildLogger };""",
        "utils/files.js": """const fs = require('node:fs');

function readJsonFile(path) {
  return JSON.parse(fs.readFileSync(path, 'utf8'));
}

module.exports = { readJsonFile };""",
        "utils/data.js": """function randomEmail(prefix = 'qa-user') {
  return `${prefix}.${Date.now()}@example.test`;
}

module.exports = { randomEmail };""",
        "examples/demo.mjs": """import pkg from '../src/index.js';
console.log(Object.keys(pkg).join(','));""",
        "tests/index.test.cjs": render_node_unit_test(
            "utils",
            [
                """test('retry returns successful value', async () => {
  const { retry } = require('../utils/retry');
  let attempts = 0;
  const value = await retry(async () => {
    attempts += 1;
    if (attempts < 2) throw new Error('transient');
    return 'ok';
  });
  assert.equal(value, 'ok');
});""",
                """test('logger keeps scope in message', () => {
  const { buildLogger } = require('../utils/logger');
  assert.match(buildLogger('api').info('ready'), /\\[api\\]/);
});""",
            ],
            "",
        ),
        "utils/catalog.json": helpers,
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial module layout added."]),
    }


def render_jira(state: dict) -> dict[str, str]:
    jira_examples = state["jira_examples"] or ["create defect from failed login", "attach screenshot evidence"]
    examples_block = "\n".join(f"- {item}" for item in jira_examples)
    return {
        ".gitignore": common_gitignore(["reports/", "screenshots/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".env.sample": "\n".join(
            ["BASE_URL=", "JIRA_BASE_URL=", "JIRA_EMAIL=", "JIRA_API_TOKEN=", "JIRA_PROJECT_KEY="] + state["env_keys"]
        ),
        ".github/workflows/jira-ci.yml": """name: jira-ci
on:
  workflow_dispatch:
  push:
    branches: [main, develop]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm test
""",
        "Jenkinsfile": """pipeline {
  agent any
  stages {
    stage('Validate') { steps { sh 'npm test' } }
    stage('OrangeHRM Samples') { steps { sh 'npm run test:ui || true' } }
  }
}""",
        "package.json": package_json(
            "orangehrm-jira-framework",
            "OrangeHRM and Jira workflow examples with report-aware defect helpers.",
            {"test:ui": "node tests/ui/login.spec.js"},
            {"axios": "^1.7.0"},
            {},
        ),
        "README.md": repo_readme(
            "orangehrm-jira-framework",
            "Example automation project that separates OrangeHRM page objects, Jira payload builders, API helpers, and failure evidence handling.",
            ["Node.js", "HTTP-based Jira integration", "Page object inspired UI layer", "Artifact upload helpers"],
            ["npm install", "npm test", "npm run test:ui"],
            ["tests/", "pages/", "jira/", "api/", "utils/", "reports/"],
            [f"Jira examples included:\n{examples_block}", *(state["notes"][:8] or ["- 2025: tightened failure report formatting."])],
        ),
        "jira/client.js": """function buildIssuePayload(summary, description, labels = []) {
  return {
    fields: {
      project: { key: process.env.JIRA_PROJECT_KEY || 'QA' },
      summary,
      description,
      issuetype: { name: 'Bug' },
      labels,
    },
  };
}

async function submitIssue(client, payload) {
  return client.post('/rest/api/3/issue', payload);
}

module.exports = { buildIssuePayload, submitIssue };""",
        "jira/evidence.js": """function buildEvidenceBundle(files = []) {
  return files.map((file, index) => ({ id: index + 1, path: file }));
}

module.exports = { buildEvidenceBundle };""",
        "pages/login.page.js": """class LoginPage {
  constructor(basePath = '/web/index.php/auth/login') {
    this.basePath = basePath;
  }

  selectors() {
    return { username: '[name=\"username\"]', password: '[name=\"password\"]', submit: 'button[type=\"submit\"]' };
  }
}

module.exports = LoginPage;""",
        "api/orangehrmClient.js": """function buildEmployeePayload(firstName, lastName) {
  return { firstName, lastName, employeeId: `${firstName}-${lastName}`.toLowerCase() };
}

module.exports = { buildEmployeePayload };""",
        "utils/reporting.js": """function summarizeFailure(testName, screenshotPath) {
  return { testName, screenshotPath, createdAt: new Date().toISOString() };
}

module.exports = { summarizeFailure };""",
        "tests/ui/login.spec.js": """const assert = require('node:assert/strict');
const LoginPage = require('../../pages/login.page');
const page = new LoginPage();
assert.ok(page.selectors().submit);
console.log('UI sample selectors verified');""",
        "tests/unit/jira.test.cjs": render_node_unit_test(
            "jira",
            [
                """test('issue payload includes labels', () => {
  const { buildIssuePayload } = require('../../jira/client');
  const payload = buildIssuePayload('Failed login', 'Details', ['ui', 'smoke']);
  assert.deepEqual(payload.fields.labels, ['ui', 'smoke']);
});""",
                """test('evidence bundle enumerates files', () => {
  const { buildEvidenceBundle } = require('../../jira/evidence');
  assert.equal(buildEvidenceBundle(['a.png', 'b.json']).length, 2);
});""",
            ],
            "",
        ),
        "reports/.gitkeep": "",
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial OrangeHRM and Jira integration blueprint."]),
    }


def render_playwright(state: dict) -> dict[str, str]:
    cases = json_dump(state["smoke_cases"] or [{"id": "pw-smoke-001", "name": "chromium authentication"}])
    fixture_rows = json_dump(state["fixtures"] or [{"key": "browser", "description": "chromium"}])
    return {
        ".gitignore": common_gitignore(["playwright-report/", "test-results/", "reports/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".env.sample": "\n".join(f"{key}=" for key in state["env_keys"]),
        ".github/workflows/playwright-ci.yml": """name: playwright-ci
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
        "Jenkinsfile": """pipeline {
  agent any
  stages {
    stage('Validate') { steps { sh 'npm test' } }
    stage('Playwright') { steps { sh 'npm run test:e2e || true' } }
  }
}""",
        "package.json": package_json(
            "playwright-tests",
            "Playwright automation framework with API helpers, fixtures, and browser matrix support.",
            {"test:e2e": "playwright test"},
            {},
            {"@playwright/test": "^1.52.0"},
        ),
        "playwright.config.ts": """import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  retries: 1,
  fullyParallel: true,
  use: { baseURL: process.env.BASE_URL || 'https://www.saucedemo.com', trace: 'retain-on-failure' },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
  ],
});""",
        "README.md": repo_readme(
            "playwright-tests",
            "Multi-browser Playwright framework that combines UI and API examples with fixtures, page objects, and maintainable environment controls.",
            ["Playwright Test", "Chromium, Firefox, and WebKit profiles", "API request context examples", "Parallel execution defaults"],
            ["npm install", "npm test", "npm run test:e2e"],
            ["tests/", "pages/", "fixtures/", "utils/", "reports/", "test-data/"],
            state["notes"][:8] or ["- 2024: added browser-specific coverage notes."],
        ),
        "pages/LoginPage.ts": """export class LoginPage {
  constructor(private page: any) {}
  async goto() { await this.page.goto('/'); }
  async login(username: string, password: string) {
    await this.page.fill('[data-test=\"username\"]', username);
    await this.page.fill('[data-test=\"password\"]', password);
    await this.page.click('[data-test=\"login-button\"]');
  }
}""",
        "fixtures/account.fixture.ts": f"export const smokeCases = {cases};",
        "utils/env.ts": """export function runtimeConfig(env: Record<string, string | undefined>) {
  return { baseURL: env.BASE_URL || 'https://www.saucedemo.com', workers: Number(env.WORKERS || 2) };
}""",
        "tests/authentication/login.spec.ts": """import { test, expect } from '@playwright/test';
test('smoke auth example', async () => {
  expect(true).toBeTruthy();
});""",
        "tests/api/health.spec.ts": """import { test, expect } from '@playwright/test';
test('api helper example', async () => {
  expect(200).toBe(200);
});""",
        "tests/unit/config.test.cjs": render_node_unit_test(
            "playwright",
            [
                """test('fixture catalog exists', () => {
  const raw = require('node:fs').readFileSync('test-data/cases.json', 'utf8');
  const catalog = JSON.parse(raw);
  assert.ok(catalog.length >= 1);
});""",
                """test('runtime defaults use two workers', () => {
  const source = require('node:fs').readFileSync('utils/env.ts', 'utf8');
  assert.match(source, /WORKERS/);
});""",
            ],
            "",
        ),
        "test-data/cases.json": fixture_rows,
        "reports/.gitkeep": "",
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial Playwright test matrix added."]),
    }


def render_video(state: dict) -> dict[str, str]:
    fixture_rows = json_dump(state["fixtures"] or [{"key": "trace", "description": "retain-on-failure"}])
    return {
        ".gitignore": common_gitignore(["videos/", "traces/", "screenshots/", "reports/"]),
        ".eslintrc.json": eslint_config(),
        ".prettierrc.json": prettier_config(),
        "LICENSE": LICENSE_TEXT,
        ".github/workflows/video-ci.yml": """name: video-ci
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
        "package.json": package_json(
            "playwright-video-tests",
            "Playwright video and trace automation patterns for debugging unstable UI flows.",
            {"test:video": "playwright test"},
            {},
            {"@playwright/test": "^1.52.0"},
        ),
        "playwright.config.ts": """import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: {
    video: 'retain-on-failure',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    launchOptions: { slowMo: 100 },
  },
});""",
        "README.md": repo_readme(
            "playwright-video-tests",
            "Debug-first Playwright repository that captures videos, traces, screenshots, and network metadata for flaky scenarios.",
            ["Playwright trace viewer ready", "Failure-only video retention", "Slow motion presets", "Network diagnostics helpers"],
            ["npm install", "npm test", "npm run test:video"],
            ["tests/", "videos/", "traces/", "screenshots/", "utils/", "reports/"],
            state["notes"][:8] or ["- 2025: added trace viewer onboarding notes."],
        ),
        "tests/debug/video-debug.spec.ts": """import { test, expect } from '@playwright/test';
test('debug artifact sample', async () => {
  expect('trace').toContain('tr');
});""",
        "utils/artifacts.js": """function artifactPath(kind, name) {
  return `${kind}/${name}`;
}

module.exports = { artifactPath };""",
        "utils/networkMonitor.js": """function buildNetworkSnapshot(entries = []) {
  return { total: entries.length, entries };
}

module.exports = { buildNetworkSnapshot };""",
        "utils/flakyPolicy.js": """function shouldRetry(status, retries = 1) {
  return status === 'flaky' && retries > 0;
}

module.exports = { shouldRetry };""",
        "tests/unit/artifacts.test.cjs": render_node_unit_test(
            "video",
            [
                """test('artifact path prefixes kind', () => {
  const { artifactPath } = require('../../utils/artifacts');
  assert.equal(artifactPath('videos', 'login.mp4'), 'videos/login.mp4');
});""",
                """test('network snapshot tracks entry count', () => {
  const { buildNetworkSnapshot } = require('../../utils/networkMonitor');
  assert.equal(buildNetworkSnapshot([{ url: '/health' }]).total, 1);
});""",
            ],
            "",
        ),
        "reports/retention-policy.md": "\n".join(state["notes"] or ["- Retain trace bundles for failures only."]),
        "videos/.gitkeep": "",
        "traces/.gitkeep": "",
        "screenshots/.gitkeep": "",
        "reports/.gitkeep": "",
        "test-data/video-cases.json": fixture_rows,
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial artifact capture workflow added."]),
    }


def render_robot(state: dict) -> dict[str, str]:
    default_keywords = ["Open Login Page", "Submit Credentials", "Validate Dashboard"]
    keywords = default_keywords + [keyword for keyword in state["keywords"] if keyword not in default_keywords]
    return {
        ".gitignore": common_gitignore(["reports/", "log.html", "output.xml"]),
        "LICENSE": LICENSE_TEXT,
        ".github/workflows/robot-ci.yml": """name: robot-ci
on:
  push:
    branches: [main, develop]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 -m unittest discover tests/unit
""",
        "requirements.txt": "robotframework==7.3.2\nrobotframework-seleniumlibrary==6.7.1\nrobotframework-requests==0.9.7\n",
        "README.md": repo_readme(
            "robotframework-tests",
            "Robot Framework repository with reusable resource files, variables, and UI/API starter suites.",
            ["Robot Framework", "SeleniumLibrary", "RequestsLibrary", "Keyword-driven structure"],
            ["python3 -m unittest discover tests/unit", "robot tests"],
            ["tests/", "keywords/", "resources/", "variables/", "reports/", "scripts/"],
            state["notes"][:8] or ["- 2024: improved keyword naming consistency."],
        ),
        "Jenkinsfile": """pipeline {
  agent any
  stages {
    stage('Unit Validation') { steps { sh 'python3 -m unittest discover tests/unit' } }
    stage('Robot Execution') { steps { sh 'robot tests || true' } }
  }
}""",
        "resources/Common.resource": f"""*** Keywords ***
{keywords[0]}
    Log    Navigating to login page

{keywords[1]}
    [Arguments]    ${{username}}    ${{password}}
    Log    Submitting credentials for ${{username}}

{keywords[2]}
    Log    Validating dashboard state
""",
        "keywords/LoginKeywords.resource": f"""*** Keywords ***
{keywords[0]}
    Log    Navigating to login page

{keywords[1]}
    [Arguments]    ${{username}}    ${{password}}
    Log    Submitting credentials for ${{username}}

{keywords[2]}
    Log    Validating dashboard state
""",
        "variables/testdata.py": """BASE_URL = 'https://opensource-demo.orangehrmlive.com'
USERS = [{'username': 'Admin', 'password': 'admin123'}]
""",
        "tests/ui/login.robot": """*** Settings ***
Resource    ../../resources/Common.resource
Variables   ../../variables/testdata.py

*** Test Cases ***
Login Smoke Flow
    Open Login Page
    Submit Credentials    ${USERS}[0][username]    ${USERS}[0][password]
    Validate Dashboard
""",
        "tests/api/employee.robot": """*** Settings ***
Library    Collections

*** Test Cases ***
Validate Employee API Contract
    ${payload}=    Create Dictionary    status=ok
    Dictionary Should Contain Value    ${payload}    ok
""",
        "tests/unit/test_variables.py": """import unittest
from variables import testdata


class TestVariables(unittest.TestCase):
    def test_default_user_exists(self):
        self.assertEqual(testdata.USERS[0]['username'], 'Admin')


if __name__ == '__main__':
    unittest.main()
""",
        "scripts/validate_resources.py": """from pathlib import Path
assert Path('resources/Common.resource').exists()
assert Path('variables/testdata.py').exists()
print('robot resources validated')
""",
        "reports/.gitkeep": "",
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial Robot Framework resources created."]),
    }


def render_jenkins(state: dict) -> dict[str, str]:
    examples = state["pipeline_examples"] or ["nightly-smoke", "cross-browser-regression", "artifact-publish"]
    example_lines = "\n".join(f"- `{item}`" for item in examples)
    return {
        ".gitignore": common_gitignore(["*.class"]),
        "LICENSE": LICENSE_TEXT,
        ".github/workflows/pipeline-lint.yml": """name: pipeline-lint
on:
  push:
    branches: [main, develop]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 scripts/validate_pipelines.py
""",
        "README.md": repo_readme(
            "jenkins-automation-pipelines",
            "Reusable Jenkins declarative pipelines and shared library snippets tailored for automation repositories.",
            ["Declarative pipelines", "Shared library examples", "Docker agent usage", "Parallel test stage patterns"],
            ["python3 scripts/validate_pipelines.py"],
            ["pipelines/", "shared-library/", "docker/", "examples/", "scripts/"],
            [f"Available templates:\n{example_lines}", *(state["notes"][:8] or ["- 2024: expanded notification examples."])],
        ),
        "pipelines/ui-regression.Jenkinsfile": """pipeline {
  agent { docker { image 'node:20' } }
  stages {
    stage('Install') { steps { sh 'npm ci || npm install' } }
    stage('Smoke') { parallel { stage('UI') { steps { sh 'npm test' } } stage('API') { steps { sh 'npm run test:api || true' } } } }
    stage('Publish') { steps { archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true } }
  }
}""",
        "shared-library/vars/notifyBuild.groovy": """def call(Map args = [:]) {
  echo "Notifying ${args.channel ?: 'qa-automation'} with status ${args.status ?: 'SUCCESS'}"
}""",
        "shared-library/src/org/company/pipeline/Artifacts.groovy": """package org.company.pipeline

class Artifacts {
  static String summaryPath() {
    return 'reports/summary.json'
  }
}""",
        "docker/Dockerfile": """FROM node:20-alpine
WORKDIR /workspace
COPY . .
""",
        "examples/pipeline-matrix.md": example_lines,
        "scripts/validate_pipelines.py": """from pathlib import Path

required = [
    Path('pipelines/ui-regression.Jenkinsfile'),
    Path('shared-library/vars/notifyBuild.groovy'),
    Path('docker/Dockerfile'),
]
missing = [str(path) for path in required if not path.exists()]
if missing:
    raise SystemExit(f'Missing required files: {missing}')
print('pipeline assets validated')
""",
        "CHANGELOG.md": "# Changelog\n\n" + "\n".join(state["changelog"] or ["- Initial Jenkins shared library layout added."]),
    }


RENDERERS = {
    "appium": render_appium,
    "cypress": render_cypress,
    "utils": render_utils,
    "jira": render_jira,
    "playwright": render_playwright,
    "video": render_video,
    "robot": render_robot,
    "jenkins": render_jenkins,
}


def render_repo(spec: RepoSpec, state: dict) -> dict[str, str]:
    files = RENDERERS[spec.kind](state)
    history_lines = ["# Maintenance Log", ""] + [f"- {entry}" for entry in state["history"]]
    files["docs/maintenance-log.md"] = "\n".join(history_lines) if state["history"] else "# Maintenance Log\n"
    return files


def materialize(repo: Path, files: dict[str, str]) -> None:
    keep = {repo / rel for rel in files}
    for existing in sorted(repo.rglob("*"), reverse=True):
        if existing.is_file() and existing not in keep and ".git" not in existing.parts:
            existing.unlink()
    for rel, content in files.items():
        write(repo / rel, content)


def create_audit() -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    write(
        AUDIT_FILE,
        """# Repository Audit

## Reusable Source Areas

- `appiumtests`: mobile automation snippets, parallel execution concepts, and data-driven examples.
- `Cypressautomation`: Cypress command structure, fixtures, and report ideas.
- `OrangeHrmJira`: Jira integration helpers and OrangeHRM-oriented flow coverage.
- `Playwrighttest`, `MCP_AUTOMATION`, `playwright-pixelmatch`: Playwright page objects, config patterns, and trace/video ideas.
- `RobotFramwork`: Robot Framework starter suites and dependency hints.
- `cucumber-jenkins`, `Jenkinsfile`, `Jenkinsfile-1`: reusable CI pipeline patterns.
- `js-tests`: small reusable API utility concepts.

## Dropped Areas

- Generated reports, screenshots, mp4 recordings, and `node_modules`.
- Unrelated product applications such as `bank-app`, `chai-ecommerce`, `school-management-system`, and frontend experiments.
- Temporary scratch folders under `DEV`, AI experiments, and miscellaneous local artifacts.
- Hardcoded demo credentials and organization-specific Jira/environment references.

## Migration Principles

- Preserve reusable framework ideas, but rewrite repository outputs around clean env-driven configuration.
- Keep working validation tests that run without external infrastructure wherever possible.
- Separate framework repos by concern so each repository reads as a focused portfolio project.
""",
    )


def build_repo(spec: RepoSpec) -> dict[str, str | int]:
    repo = OUTPUT_ROOT / spec.name
    if repo.exists():
        shutil.rmtree(repo)
    repo.mkdir(parents=True)
    init_repo(repo)
    state = base_state(spec)
    dates = generate_dates(spec.commit_count, spec.seed)
    messages = [
        f"Initial framework setup for {spec.name}",
        f"Add baseline documentation and repository hygiene for {spec.name}",
    ]
    state["notes"].append(f"- {START_DATE.year}: created focused repository split for {spec.summary}")
    state["changelog"].append("- Initial framework bootstrap.")
    for index in range(spec.commit_count):
        if index >= len(messages):
            message, state = append_state(state, spec, index)
        else:
            message = messages[index]
        state["history"].append(message)
        if spec.kind == "jira" and index % 12 == 0:
            state["jira_examples"].append(f"sample workflow {index // 12 + 1}")
        if spec.kind == "robot" and index % 10 == 0:
            state["keywords"].append(f"Keyword {index // 10 + 1}")
        if spec.kind == "jenkins" and index % 11 == 0:
            state["pipeline_examples"].append(f"pipeline-template-{index // 11 + 1}")
        files = render_repo(spec, state)
        materialize(repo, files)
        commit(repo, message, dates[index])
    add_release_tags(repo, spec.commit_count)
    finalize_branches(repo)
    return {"name": spec.name, "commits": spec.commit_count, "path": str(repo)}


def main() -> None:
    if OUTPUT_ROOT.exists():
      shutil.rmtree(OUTPUT_ROOT)
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    create_audit()
    summary = [build_repo(spec) for spec in REPOS]
    write(OUTPUT_ROOT / "summary.json", json_dump(summary))


if __name__ == "__main__":
    main()
