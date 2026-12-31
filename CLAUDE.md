# TaskFlow DevOps project: implementation plan

Cloud Computing course group project by Isam Zia and Hooria Khan. Plan dated 31 December 2026.

## Working rules for Claude Code

- Work on one phase at a time, in order. Stop at the end of each phase so we can review.
- Follow the branch names and commit messages in this plan. Never commit directly to `main` after the first commit.
- Isam and Hooria share one laptop, each with their own folder and Git identity. At the start of every session, run `git config user.name` and ask who is working now. If the two do not match, stop and say so.
- Do only the current person's tasks from this plan. Never change the Git identity, or commit one person's work under the other's name.
- When both worked on a change together, commit from the folder of whoever is typing and add a `Co-authored-by` line for the other.
- Never write passwords, tokens, keys or `.env` files into the repository. Use placeholders and environment variables.
- Run `ruff check .` and `pytest` before every commit.
- Ask before running any command that creates, changes or deletes Azure resources.

## The project: a small task manager

Build **TaskFlow**, a Task Management System from the brief’s own list, in Python Flask with SQLite. It is small enough to finish quickly, so most of your effort goes into the pipelines. The brief says application complexity is not the main grading criterion.

| Module | What it does | Automated tests |
| --- | --- | --- |
| Accounts | Register, log in, log out; passwords stored hashed | Register, login, wrong password, blocked when logged out |
| Tasks | Create, edit, delete, mark complete; title, due date, priority | Create, edit, complete, delete, cannot see another user’s task |
| Dashboard | Counts of open, done and overdue tasks | Counts match the seeded tasks |
| `/health` | Returns `status` and the running `version` | Returns 200 and a version |

The `/health` version matters most: both pipelines read it to prove that the new release is live. Save the priority filter for Scenario C, where the brief asks for a new feature.

## Settle these four things first

1. **Team size.** The brief asks for 3–4 students and you are two. Ask your instructor to approve a pair in writing, or add a third member before work starts.
2. **Azure access.** [Azure for Students](https://azure.microsoft.com/en-us/free/students) gives US$100 of credit for 12 months without a card, to full-time university students with a school email. Activate it today, because everything after Phase 4 depends on it.
3. **Allowed regions.** Student subscriptions can only deploy to a few regions, and the list [varies per subscription](https://learn.microsoft.com/answers/a/12873397). In the portal, open Policy > Assignments > “Allowed resource deployment regions” and write down the regions listed there.
4. **Permission to create a service principal.** Jenkins needs one. Some universities block this, so run the Phase 5 command early. If it fails, use the fallback in Phase 7.

Open question: the brief gives no submission date. Set your own dates against the phases once you know it, and keep the last stretch for screenshots, the report and rehearsal.

## Architecture

Both pipelines deploy the same app to the same Azure App Service, but on different Git events.

```mermaid
flowchart TD
  GH["GitHub repository"] -->|"merge to main (webhook)"| J["Jenkins<br/>Docker on Isam's laptop<br/>stored service principal"]
  GH -->|"release tag, such as v1.0.0"| A["GitHub Actions<br/>GitHub-hosted runners<br/>OIDC, no stored password"]
  J -->|push image| D["Docker Hub"]
  A -->|push image| D
  subgraph AZ["Azure: rg-taskflow"]
    S["App Service (Linux container)<br/>SQLite file in /home"] -->|logs and metrics| M["Azure Monitor"]
  end
  J -->|"set image, verify"| S
  A -->|"set image, verify"| S
  D -->|pull image| S
```

**Why different triggers:** if both deployed on every push to `main`, they would overwrite each other. Jenkins therefore deploys each merge to `main`, and GitHub Actions deploys each version tag. GitHub Actions also tests every push and pull request.

Jenkins, on every merge to `main`:

```mermaid
flowchart LR
  A[Checkout] --> B[Install dependencies] --> C[Build] --> D[Test] --> E[Docker build] --> F[Publish image] --> G[Deploy to Azure] --> H[Verify]
```

GitHub Actions, on every version tag:

```mermaid
flowchart LR
  A[Checkout] --> B[Install dependencies] --> C[Test] --> D[Log in to Docker Hub] --> E[Build and publish image] --> F[Azure sign-in with OIDC] --> G[Deploy to Azure] --> H[Verify]
```

A failed test stops both pipelines before Azure is touched.

Tag a release only after the Jenkins run for that merge has finished, because the last deployment wins.

## Who does what

Each of you owns one pipeline and reviews the other’s. The brief expects every member to understand the full process, so swap in rehearsal and explain each other’s half.

| Area | Isam | Hooria |
| --- | --- | --- |
| Application | Tasks module and its tests | Accounts, dashboard and their tests |
| Containers and cloud | Dockerfile, Docker Hub | Azure resources and sign-in |
| Pipeline | Jenkins | GitHub Actions |
| Scenarios | A (success), B (failed test) | C (new feature), D (recovery) |
| Monitoring and report | Architecture and Jenkins chapters | Azure Monitor, Actions and comparison chapters |

If a third member joins, give them the dashboard, monitoring and Scenario D.

## Git rules and repository layout

Nothing goes straight to `main` after the first commit: every change is an issue, a branch, a pull request and a review by the other person.

1. Create an issue, assign it, and add it to the GitHub Projects board (To do, In progress, Review, Done).
2. Branch from an up-to-date `main`: `git switch main && git pull && git switch -c feature/tasks`.
3. Commit in small steps using `type: what changed`, with types `feat`, `fix`, `test`, `docs`, `build`, `ci` and `chore`.
4. Push, then open a pull request containing `Closes #4` so the issue closes on merge.
5. The other person leaves at least one real comment, then approves. Use a merge commit, not squash, so every commit stays visible.

Use an email linked to your own GitHub account in the setup below. Otherwise your commits will not count as your contributions.

### Sharing one laptop

Both partners work on Isam's laptop. Each has a separate folder, so commits never land under the wrong name.

Isam creates `Task-Flow` in Phase 1. Hooria then clones into her own folder:

```bash
# Isam, inside Task-Flow
git config user.name "Isam Zia"
git config user.email "ISAM_GITHUB_EMAIL"
git remote set-url origin https://isamzia11@github.com/isamzia11/Task-Flow.git

# Hooria, from the parent folder
git clone https://HooriaKhankhattak@github.com/isamzia11/Task-Flow.git taskflow-hooria
cd taskflow-hooria
git config user.name "Hooria Khan"
git config user.email "hooriakhankhattak0@gmail.com"
```

1. Do not use `--global` for these settings, because it would apply one name to both folders.
2. The username in the address makes Git ask for and save each person's sign-in separately.
3. Keep two browser profiles, one per GitHub account. Each person opens, reviews and approves pull requests from their own profile.
4. Take turns: whoever owns the task sits at the keyboard, in their own folder.
5. Before pushing, run `git log -1 --format='%an <%ae>'` and check that the name is right.
6. For work done together, end the commit message with a blank line, then `Co-authored-by: NAME <EMAIL>` for the other person.

```text
Task-Flow/
  app/                    Flask app: accounts, tasks, dashboard, templates
  tests/                  pytest tests, one file per module
  scripts/verify.sh       checks that the expected version is live
  jenkins/Dockerfile      Jenkins with Docker and Azure CLI added
  .github/workflows/      ci.yml and release.yml
  docs/                   diagrams, screenshots, report
  Dockerfile  Jenkinsfile  README.md  .env.example
  .gitignore  .dockerignore  pytest.ini
  requirements.txt  requirements-dev.txt
```

## Build steps and commits

Work through these ten phases in order. Each one ends with a merged pull request and saved screenshots in `docs/screenshots/`.

### Phase 1: Repository and board (both)

1. Isam creates a public repository `Task-Flow` on GitHub, then runs `git init` in `Task-Flow`, sets his identity, adds the skeleton and pushes `main`.
2. Isam adds Hooria as a collaborator. Hooria accepts the invitation in her own browser profile, then clones into `taskflow-hooria` (see Sharing one laptop).
3. Protect `main`: require a pull request and one approval.
4. Create the Projects board and one issue per phase, assigned to its owner.

```text
chore: add project skeleton and gitignore        (Isam, main)
docs: add README with features and setup         (Hooria, docs/readme)
chore: add env example without real values       (Hooria, docs/readme)
```

Screenshots: collaborators page, project board, branch protection.

### Phase 2: Application and tests (split)

1. Isam adds the app factory, database setup and `/health` first, because Hooria’s work depends on them.
2. Hooria builds accounts while Isam builds tasks, each on their own branch.
3. Hooria adds the dashboard. Read `SECRET_KEY` and `DATABASE_PATH` from environment variables, never from code.
4. Run `ruff check --fix .`, `pytest` and the app locally before each pull request.

```text
feat: add app factory, SQLite setup and health   (Isam, feature/app-base)
test: cover health endpoint                      (Isam, feature/app-base)
feat: add register, login and logout             (Hooria, feature/accounts)
test: cover login and access rules               (Hooria, feature/accounts)
feat: add create, edit, complete, delete task    (Isam, feature/tasks)
test: cover task actions and ownership           (Isam, feature/tasks)
feat: add dashboard counts                       (Hooria, feature/dashboard)
test: check dashboard counts                     (Hooria, feature/dashboard)
```

Screenshots: app running locally, passing tests, a reviewed pull request.

### Phase 3: Simulated merge conflict (both)

1. From the same `main`, Isam changes the README tagline on `docs/tagline-a` and Hooria changes the same line on `docs/tagline-b`.
2. Merge Isam’s pull request. GitHub now reports a conflict on Hooria’s.
3. Hooria runs `git fetch`, then `git merge origin/main`, edits out the conflict markers, runs `git status`, commits and pushes.

```text
docs: reword tagline                             (Isam, docs/tagline-a)
docs: shorten tagline                            (Hooria, docs/tagline-b)
merge: resolve README tagline conflict           (Hooria, docs/tagline-b)
```

Screenshots: conflict message, markers in the editor, `git log --oneline --graph --all`.

### Phase 4: Docker (Isam, reviewed by Hooria)

1. Add the `Dockerfile` and a `.dockerignore` that excludes `.git`, `.venv`, `.env` and `*.db`.
2. Build, run, read the logs, then stop and remove the container.
3. Create a public Docker Hub repository `taskflow` and an access token with read and write scope.
4. Push version `0.1.0`. Hooria opens a GitHub Codespace from her account, then pulls and runs it there. This covers “another environment” without a second laptop.

```bash
docker build --platform linux/amd64 --build-arg APP_VERSION=0.1.0 -t DOCKERHUB_USER/taskflow:0.1.0 .
docker run -d --platform linux/amd64 --name taskflow -p 8000:8000 -e SECRET_KEY=local-only DOCKERHUB_USER/taskflow:0.1.0
docker logs taskflow
curl http://localhost:8000/health
docker stop taskflow && docker rm taskflow
docker login -u DOCKERHUB_USER
docker push DOCKERHUB_USER/taskflow:0.1.0
```

Keep `--platform linux/amd64`: Isam's Mac has an ARM chip, so Docker would otherwise build an ARM image, which the App Service plan used here cannot run. The Jenkins build uses the same flag.

```text
build: add Dockerfile and dockerignore           (Isam, build/docker)
ci: add version check script                     (Isam, build/docker)
docs: add Docker run instructions                (Isam, build/docker)
```

Screenshots: build output, running container, logs, Docker Hub tag, Hooria’s pull.

### Phase 5: Azure (Hooria, reviewed by Isam)

Run these in Azure Cloud Shell (Bash). Use a region from your allowed list and a globally unique app name.

```bash
RG=rg-taskflow; LOC=YOUR_REGION; APP=YOUR_WEBAPP_NAME
az group create -n $RG -l $LOC
az appservice plan create -g $RG -n plan-taskflow -l $LOC --is-linux --sku B1
az webapp create -g $RG -p plan-taskflow -n $APP --https-only true \
  --container-image-name docker.io/DOCKERHUB_USER/taskflow:0.1.0
az webapp config appsettings set -g $RG -n $APP --output none --settings \
  WEBSITES_PORT=8000 WEBSITES_ENABLE_APP_SERVICE_STORAGE=true \
  DATABASE_PATH=/home/data/taskflow.db SECRET_KEY=$(openssl rand -hex 32)
az webapp log config -g $RG -n $APP --docker-container-logging filesystem
az webapp show -g $RG -n $APP --query defaultHostName -o tsv
```

App Service [assumes port 80 and does not keep files](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container) unless told otherwise, so both `WEBSITES_` settings are required. Have the app create the `/home/data` folder if it is missing.

Now create the GitHub identity, which has no password to leak:

```bash
APP_ID=$(az webapp show -g $RG -n $APP --query id -o tsv)
az identity create -g $RG -n id-github
PRINCIPAL=$(az identity show -g $RG -n id-github --query principalId -o tsv)
az role assignment create --assignee-object-id $PRINCIPAL \
  --assignee-principal-type ServicePrincipal \
  --role "Website Contributor" --scope $APP_ID
az identity federated-credential create -g $RG --identity-name id-github \
  -n github-production --issuer https://token.actions.githubusercontent.com \
  --audiences api://AzureADTokenExchange \
  --subject "repo:OWNER@OWNER_ID/Task-Flow@REPO_ID:environment:production"
```

**Most likely failure:** older tutorials use `repo:OWNER/Task-Flow:...`. Repositories created after 15 July 2026 [include numeric IDs in the subject](https://docs.github.com/en/actions/reference/security/oidc), so the old form will be rejected. Open `https://api.github.com/repos/OWNER/Task-Flow` and copy `owner.id` and `id`. Upper and lower case must match exactly.

Last, create the Jenkins sign-in. Enter the output straight into Jenkins in Phase 7. Until then keep it in a password manager, and never screenshot it:

```bash
az ad sp create-for-rbac -n sp-taskflow-jenkins \
  --role "Website Contributor" --scopes $APP_ID
```

```text
docs: add Azure setup commands                   (Hooria, docs/azure-setup)
docs: explain app settings and hosting choice    (Hooria, docs/azure-setup)
```

Screenshots: resource group, App Service overview, setting names with values hidden, live site.

### Phase 6: GitHub Actions (Hooria, reviewed by Isam)

1. Add `ci.yml` and check that it runs on the pull request.
2. Make the `test` and `docker-build` checks required on `main`.
3. Create an environment named `production`, then add the settings below.
4. Merge `release.yml`, then release: `git switch main && git pull && git tag v1.0.0 && git push origin v1.0.0`.

| Kind | Name |
| --- | --- |
| Repository secrets | `DOCKERHUB_TOKEN`, `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` |
| Repository variables | `DOCKERHUB_USERNAME`, `AZURE_RESOURCE_GROUP`, `AZURE_WEBAPP_NAME` |

`AZURE_CLIENT_ID` is the client ID of `id-github`, not of the Jenkins service principal.

```text
ci: run lint and tests on push and pull request  (Hooria, ci/github-actions)
ci: build and smoke test Docker image            (Hooria, ci/github-actions)
ci: publish and deploy tagged releases           (Hooria, ci/github-release)
ci: allow redeploying an existing image tag      (Hooria, ci/github-release)
```

Screenshots: green CI run, green release run, `/health` showing `v1.0.0`.

### Phase 7: Jenkins (Isam, reviewed by Hooria)

```bash
docker build -t taskflow-jenkins jenkins/
docker run -d --name jenkins -p 8080:8080 \
  -v jenkins_home:/var/jenkins_home \
  -v /var/run/docker.sock:/var/run/docker.sock taskflow-jenkins
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open `http://localhost:8080`, install the suggested plugins plus the GitHub plugin, and set a strong admin password.
2. Add three credentials: `dockerhub` (username and token), `azure-sp` (username is `appId`, password is `password`) and `azure-tenant-id` (secret text).
3. Create a Pipeline project using “Pipeline script from SCM”, your repository, branch `*/main` and script path `Jenkinsfile`.
4. Run `ngrok http 8080`. In GitHub, add a webhook to `https://YOUR-NGROK-ADDRESS/github-webhook/`, with the final slash, content type JSON and push events only.
5. Click Build Now once so Jenkins registers the trigger. After that, merges start builds automatically.

If ngrok is unavailable on demo day, add `pollSCM('H/2 * * * *')` to the triggers. The brief accepts “another automated trigger”. This Jenkins container controls Docker on your laptop, so close ngrok when you are not using it.

**If your university blocks the service principal:** use the [OpenID Connect Provider plugin](https://plugins.jenkins.io/oidc-provider) to give Jenkins its own identity token. Trust that issuer with a second federated credential on `id-github`, then sign in with `az login --service-principal --federated-token`. Allow extra time, as this route needs more setup.

```text
build: add Jenkins image with Docker and az      (Isam, ci/jenkins)
ci: add Jenkinsfile checkout, build and test     (Isam, ci/jenkins)
ci: add Docker publish stage to Jenkins          (Isam, ci/jenkins)
ci: add Azure deploy and verify stages           (Isam, ci/jenkins)
```

Screenshots: dashboard, credential names, webhook delivery with a green tick, all eight stages green.

### Phase 8: Failure and recovery scenarios (split)

Run Scenarios A to D from the table further down, one at a time, and screenshot each before moving on.

### Phase 9: Monitoring (Hooria, reviewed by Isam)

1. Stream live logs with `az webapp log tail -g $RG -n $APP`, and find the deployment logs in the portal.
2. In App Service > Health check, set the path to `/health`.
3. In Azure Monitor > Metrics, chart requests, response time and HTTP 5xx errors.
4. Create one alert rule that emails you both when HTTP 5xx errors appear.
5. Write down five common deployment errors and their fixes: wrong port, bad image tag, missing setting, sign-in rejected, region blocked.

```text
docs: add monitoring guide and common errors     (Hooria, docs/monitoring)
```

Screenshots: log stream, health check, metrics chart, alert rule.

### Phase 10: Report and rehearsal (both)

1. Export the diagrams, write the report, and fill in the contribution table from your merged pull requests.
2. Rehearse the whole demo twice, swapping roles the second time.
3. After grading, delete everything with `az group delete -n rg-taskflow`. A stopped app on a B1 plan still uses credit.

```text
docs: add architecture and pipeline diagrams     (Isam, docs/report-isam)
docs: add Jenkins and architecture chapters      (Isam, docs/report-isam)
docs: add Azure, Actions and comparison chapters (Hooria, docs/report-hooria)
docs: add screenshots and contributions          (Hooria, docs/report-hooria)
```

## Pipeline files

Copy these in the phase that names them, then learn each line: you will explain the Jenkinsfile and the workflow YAML in the demo. Replace `DOCKERHUB_USER` and `YOUR_WEBAPP_NAME`.

What was checked: the workflows pass the `actionlint` checker, and the start command and `verify.sh` ran correctly against a small sample app. The two Docker images, the Jenkinsfile and the Azure deployment have not been run, so expect some small fixes there.

### Dockerfile

```dockerfile
FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "app:create_app()"]
```

Keep one worker: SQLite on Azure’s shared `/home` storage can lock up when several processes write at once.

`requirements.txt` holds Flask and gunicorn. `requirements-dev.txt` holds `-r requirements.txt`, pytest and ruff. `pytest.ini` needs `pythonpath = .` under `[pytest]`.

### scripts/verify.sh

```bash
#!/usr/bin/env bash
# Usage: verify.sh <base-url> <expected-version>
set -u
for attempt in $(seq 1 "${TRIES:-30}"); do
  body=$(curl -fsS --max-time 10 "$1/health" 2>/dev/null || true)
  echo "Attempt $attempt: ${body:-no response}"
  if echo "$body" | grep -Eq "\"version\": ?\"$2\""; then
    echo "Version $2 is live"
    exit 0
  fi
  sleep "${WAIT:-10}"
done
echo "Version $2 did not come up"
exit 1
```

### .github/workflows/ci.yml

```yaml
name: CI
on:
  push:
    branches: ["**"]
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: pip
          cache-dependency-path: requirements*.txt
      - run: pip install -r requirements-dev.txt
      - run: ruff check .
      - run: pytest
  docker-build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: docker build --build-arg APP_VERSION=ci -t taskflow:ci .
      - run: docker run -d --name taskflow -p 8000:8000 -e SECRET_KEY=ci-only taskflow:ci
      - run: WAIT=2 bash scripts/verify.sh http://localhost:8000 ci
      - if: always()
        run: docker logs taskflow
```

### .github/workflows/release.yml

```yaml
name: Release to Azure
on:
  push:
    tags: ["v*.*.*"]
  workflow_dispatch:
    inputs:
      image_tag:
        description: Existing Docker Hub tag to redeploy
        required: true
permissions:
  contents: read
concurrency: azure-production
env:
  IMAGE: ${{ vars.DOCKERHUB_USERNAME }}/taskflow
  TAG: ${{ inputs.image_tag || github.ref_name }}
jobs:
  publish:
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install -r requirements-dev.txt
      - run: pytest
      - uses: docker/login-action@v4
        with:
          username: ${{ vars.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          context: .
          push: true
          build-args: APP_VERSION=${{ env.TAG }}
          tags: ${{ env.IMAGE }}:${{ env.TAG }}
  deploy:
    needs: publish
    if: always() && (needs.publish.result == 'success' || github.event_name == 'workflow_dispatch')
    runs-on: ubuntu-latest
    environment: production
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v7
      - uses: azure/login@v3
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}
      - name: Deploy and verify
        env:
          RG: ${{ vars.AZURE_RESOURCE_GROUP }}
          APP: ${{ vars.AZURE_WEBAPP_NAME }}
        run: |
          az webapp config container set -g "$RG" -n "$APP" \
            --container-image-name "docker.io/$IMAGE:$TAG" --output none
          az webapp restart -g "$RG" -n "$APP"
          HOST=$(az webapp show -g "$RG" -n "$APP" --query defaultHostName -o tsv)
          bash scripts/verify.sh "https://$HOST" "$TAG"
```

The manual `image_tag` input is your recovery button: it skips the build and redeploys an image that already exists.

### jenkins/Dockerfile

```dockerfile
FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv curl \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m venv /opt/az \
 && /opt/az/bin/pip install --no-cache-dir azure-cli \
 && ln -s /opt/az/bin/az /usr/local/bin/az
COPY --from=docker:cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:cli /usr/local/libexec/docker/cli-plugins /usr/local/libexec/docker/cli-plugins
```

### Jenkinsfile

```groovy
pipeline {
  agent any
  options {
    disableConcurrentBuilds()
    skipDefaultCheckout(true)
    timeout(time: 30, unit: 'MINUTES')
  }
  triggers { githubPush() }
  environment {
    IMAGE = 'DOCKERHUB_USER/taskflow'
    RG    = 'rg-taskflow'
    APP   = 'YOUR_WEBAPP_NAME'
    AZURE_CONFIG_DIR = "${WORKSPACE}/.azure"
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script {
          def sha = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
          env.TAG = "jenkins-${env.BUILD_NUMBER}-${sha}"
        }
      }
    }
    stage('Install dependencies') {
      steps { sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt' }
    }
    stage('Build') {
      steps { sh '.venv/bin/python -m compileall -q app && .venv/bin/ruff check app tests' }
    }
    stage('Test') {
      steps { sh '.venv/bin/pytest --junitxml=reports/junit.xml' }
      post { always { junit 'reports/junit.xml' } }
    }
    stage('Docker build') {
      steps { sh 'docker build --platform linux/amd64 --build-arg APP_VERSION=$TAG -t $IMAGE:$TAG .' }
    }
    stage('Publish image') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub',
            usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin'
          sh 'docker push $IMAGE:$TAG'
        }
      }
    }
    stage('Deploy to Azure') {
      steps {
        withCredentials([
            usernamePassword(credentialsId: 'azure-sp',
              usernameVariable: 'AZ_ID', passwordVariable: 'AZ_SECRET'),
            string(credentialsId: 'azure-tenant-id', variable: 'AZ_TENANT')]) {
          sh '''
            az login --service-principal -u "$AZ_ID" -p "$AZ_SECRET" -t "$AZ_TENANT" --output none
            az webapp config container set -g "$RG" -n "$APP" \
              --container-image-name "docker.io/$IMAGE:$TAG" --output none
            az webapp restart -g "$RG" -n "$APP"
            az webapp show -g "$RG" -n "$APP" --query defaultHostName -o tsv > host.txt
          '''
        }
      }
    }
    stage('Verify') {
      steps { sh 'bash scripts/verify.sh "https://$(cat host.txt)" "$TAG"' }
    }
  }
  post { always { sh 'docker logout || true; az logout || true; rm -rf .azure' } }
}
```

## Failure and recovery scenarios

Each scenario uses one small, controlled change, and only Scenario D can take the live site down briefly.

| Scenario | Steps | Proof to capture |
| --- | --- | --- |
| A. Successful deployment (Isam) | Change the page heading in a pull request and merge it. Jenkins starts from the webhook. | Eight green stages; `/health` shows the new `jenkins-` tag |
| B. Failed build (Isam) | On `demo/failed-test`, change an expected value in one test and open a pull request. Then point the Jenkins job at `*/demo/failed-test` and click Build Now. | Actions check red and merge blocked; Jenkins stops at Test; the log line naming the test |
| B. Fix (Isam) | Set the Jenkins job back to `*/main` first. Then fix the test, push and merge. | Both pipelines green again |
| C. New feature (Hooria) | Build the priority filter on `feature/priority-filter`, merge, wait for Jenkins, then tag `v1.1.0`. | Release run green; filter working on the public site |
| D. Recovery (Hooria) | Run the release workflow by hand with `image_tag` set to `broken-demo`, which does not exist. Verify fails after 5–10 minutes. Run it again with `v1.1.0`. | Red run, Azure log showing the failed image pull, green rerun, `/health` back on `v1.1.0` |

```text
feat: update landing page heading                (Isam, feature/heading)
test: break dashboard count on purpose           (Isam, demo/failed-test)
fix: restore correct dashboard count             (Isam, demo/failed-test)
feat: filter tasks by priority                   (Hooria, feature/priority-filter)
test: cover priority filter                      (Hooria, feature/priority-filter)
```

## Submission checklist

These are the 15 items the brief requires, with the phase that produces each one.

- [ ] GitHub repository URL (Phase 1)
- [ ] Docker Hub image URL (Phase 4)
- [ ] Public Azure application URL (Phase 5)
- [ ] Dockerfile (Phase 4)
- [ ] Jenkinsfile (Phase 7)
- [ ] GitHub Actions workflow files (Phase 6)
- [ ] Jenkins execution screenshots (Phase 7, Scenario A)
- [ ] GitHub Actions execution screenshots (Phase 6, Scenario C)
- [ ] Successful Azure deployment screenshots (Phases 5 to 7)
- [ ] Failed pipeline screenshots (Scenarios B and D)
- [ ] System architecture diagram (above)
- [ ] Jenkins pipeline diagram (above)
- [ ] GitHub Actions pipeline diagram (above)
- [ ] Technical project report (Phase 10)
- [ ] Individual contribution details (Phase 10)

Before submitting, search the repository and every screenshot for passwords, tokens and keys. If one was ever committed, replace it at the source, because deleting the file leaves it in Git history.

**Report chapters:** application; Git and collaboration; Docker, including virtual machines against containers; Jenkins, including controller against agent and Freestyle against Pipeline; GitHub Actions; Azure hosting and security; Scenarios A to D; monitoring; Jenkins against GitHub Actions; contributions.

## Final demonstration

This order covers all 15 points in the brief. Start the live deployment early, so it finishes while you talk.

1. **Isam:** show the live app and repository, then the branches, a reviewed pull request and the resolved conflict.
2. **Hooria:** merge a prepared pull request. This starts Jenkins in front of the examiner.
3. **Isam:** explain the Dockerfile and Docker Hub tags, then the Jenkins dashboard, the running pipeline and the Jenkinsfile.
4. **Hooria:** show the Azure resources, then reload the site to show the change deployed.
5. **Hooria:** push a release tag and explain the workflow YAML while it runs.
6. **Isam:** show the failed-test pull request and explain why nothing was deployed.
7. **Hooria:** redeploy the previous version with the recovery input.
8. **Both:** compare the two tools using the table below.

|  | Jenkins | GitHub Actions |
| --- | --- | --- |
| Hosting | You install, update and secure it | GitHub runs it |
| Configuration | Jenkinsfile (Groovy) | YAML workflow files |
| Trigger setup | Needs a webhook that can reach your server | Built in |
| Azure sign-in here | Stored service principal secret | Short-lived OIDC token |
| Extensions | Plugins on your server | Actions referenced in YAML |
| Best fit | Private networks and custom machines | Projects already on GitHub |

Keep a full set of screenshots open as a backup in case the internet or ngrok fails.
