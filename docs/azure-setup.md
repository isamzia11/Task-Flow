# Azure setup

TaskFlow runs at <https://taskflow-isam-hooria.azurewebsites.net>.

These commands create everything it needs. Run them in Azure Cloud Shell (Bash), signed in as an Owner of the subscription. We used Isam's Azure for Students subscription.

If Cloud Shell disconnects, set these variables again before you continue:

```bash
RG=rg-taskflow
LOC=malaysiawest
APP=taskflow-isam-hooria
```

## 1. Find the allowed regions

Student subscriptions can use only a few regions, and the list differs for each one:

```bash
az policy assignment list --query "[].{policy:displayName, settings:parameters}" -o json
```

Ours allows Austria East, UAE North, Korea Central, Malaysia West and Poland Central.

## 2. Turn on the services

A new subscription has these turned off. This is free and can take a few minutes.

```bash
az provider register -n Microsoft.Web --wait
az provider register -n Microsoft.ManagedIdentity --wait
```

## 3. Create the website

The B1 plan uses credit from the moment it is created, even while the app is stopped.

```bash
az group create -n $RG -l uaenorth
az appservice plan create -g $RG -n plan-taskflow -l $LOC --is-linux --sku B1
az webapp create -g $RG -p plan-taskflow -n $APP --https-only true \
  --container-image-name docker.io/isamzia11/taskflow:0.1.0
```

The resource group is in UAE North because we tried that region first. A group can hold resources from other regions.

## 4. Add the settings

The secret key is generated here and never shown:

```bash
az webapp config appsettings set -g $RG -n $APP --output none --settings \
  WEBSITES_PORT=8000 WEBSITES_ENABLE_APP_SERVICE_STORAGE=true \
  DATABASE_PATH=/home/data/taskflow.db SECRET_KEY=$(openssl rand -hex 32)
az webapp log config -g $RG -n $APP --docker-container-logging filesystem
```

Running the first command again creates a new secret key, which logs everyone out.

## 5. Check the site

From the project folder:

```bash
bash scripts/verify.sh https://taskflow-isam-hooria.azurewebsites.net 0.1.0
```

The first start can take a few minutes.

## 6. Create the GitHub Actions sign-in

GitHub Actions signs in with a short-lived token (OIDC), so there is no password to store:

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
  --subject "repo:isamzia11@148520364/Task-Flow@1519286009:environment:production"
```

The numbers are the public GitHub IDs of the owner and the repository. Newer repositories must include them, and capital letters must match.

## 7. Create the Jenkins sign-in

This prints a password. Put it straight into a password manager, then into Jenkins. Never screenshot it or save it in this repository.

```bash
APP_ID=$(az webapp show -g $RG -n $APP --query id -o tsv)
az ad sp create-for-rbac -n sp-taskflow-jenkins \
  --role "Website Contributor" --scopes $APP_ID
```

## Delete everything

After grading, this deletes the site, its data and the plan, which stops the charges. It cannot be undone.

```bash
az group delete -n $RG
```

The Jenkins sign-in is stored outside the resource group, so delete it separately in Microsoft Entra ID.

## Why these settings

| Setting | Why it is needed |
| --- | --- |
| `WEBSITES_PORT` | The app listens on port 8000, but Azure assumes port 80. |
| `WEBSITES_ENABLE_APP_SERVICE_STORAGE` | Keeps files in `/home` when the container restarts or is replaced. |
| `DATABASE_PATH` | Puts the SQLite database in `/home`, so accounts and tasks are kept. |
| `SECRET_KEY` | Signs login sessions. The app does not start without it. |

We checked the storage by adding a task, restarting the site and finding the task still there.

HTTPS only is also turned on, so passwords are never sent over plain HTTP.

## Why App Service

| Option | Why we did or did not choose it |
| --- | --- |
| **App Service (chosen)** | Runs our Docker image and gives us a public HTTPS address, logs and monitoring, with no server to maintain. |
| Virtual machine | We would have to install Docker, set up HTTPS and apply security updates ourselves. |
| Kubernetes (AKS) | Made for running many containers. It is too complex for one small app. |

We use the B1 plan with one copy of the app, because SQLite is a single file and can lock up when several processes write to it at once. A larger app would need a separate database, such as Azure Database for PostgreSQL.

## Why Malaysia West

UAE North is closer to us and is on our allowed list, but our limit there for B1 plans is 0, so Azure refused to create the plan. Malaysia West was the next region we tried, and it worked.

## Who can deploy

GitHub Actions and Jenkins each have their own sign-in. Both get only the Website Contributor role, and only on this website, so neither can change anything else in the subscription.
