# Monitoring

How we watch the live site at <https://taskflow-isam-hooria.azurewebsites.net>, and what to check when a deployment fails.

To watch the site in the Azure portal, open **App Services > taskflow-isam-hooria**.

## Quick check

```bash
curl https://taskflow-isam-hooria.azurewebsites.net/health
```

A working site returns `"status":"ok"` and the version that is running. Both pipelines read the same page after they deploy.

## Logs

| Log | Where to find it | What it shows |
| --- | --- | --- |
| Live log | **Log stream** | The app starting, and any Python errors |
| Deployment log | **Deployment Center > Logs** | Azure downloading the image and starting the container |

If the live log stays empty, turn off **Try our preview experience** on that page. Azure shows the app's normal `INFO` lines in red, so read the words rather than the colour.

The live log is also available from Azure Cloud Shell:

```bash
RG=rg-taskflow
APP=taskflow-isam-hooria
az webapp log tail -g $RG -n $APP
```

![Live log of the app starting](screenshots/phase-9-log-stream.jpg)

## Health check

Azure opens `/health` regularly to check that the app is working. This is set in **Health check**, with the path `/health`. Saving a change there restarts the app.

We run one copy of the app, so Azure keeps it online even when the check fails. It replaces the copy after one hour of failed checks.

![Health check setting](screenshots/phase-9-health-check.jpg)

## Charts

In **Metrics**, we chart three values:

| Metric | Aggregation | What it tells us |
| --- | --- | --- |
| Requests | Sum | How busy the site is |
| Response Time | Avg | How long pages take |
| Http Server Errors | Sum | How many requests failed with a 5xx error |

The large group of errors below is Scenario D, when we deployed an image that does not exist.

![Requests and server errors](screenshots/phase-9-requests-errors.jpg)

The slow responses happened around deployments and the Scenario D outage.

![Response time](screenshots/phase-9-response-time.jpg)

## Email alert

The rule `alert-taskflow-5xx` emails both of us when there is at least one 5xx error within 5 minutes. Azure checks every minute. The addresses are in the action group `ag-taskflow`, and each person must confirm their address before Azure sends them alerts.

A deployment restarts the app, so it can also set off the alert. Check `/health` before looking for a fault.

The rule costs US$0.10 a month. Deleting the `rg-taskflow` resource group removes the rule and the action group.

![Alert rule](screenshots/phase-9-alert-rule.jpg)

## Five common deployment errors

| Error | What you see | Fix |
| --- | --- | --- |
| Wrong port | The container starts, but Azure gets no answer and stops it | Set `WEBSITES_PORT` to `8000`, the port gunicorn uses |
| Bad image tag | The deployment log says the image was not found, and the site returns 503 | Run the release workflow by hand with a tag that exists on Docker Hub |
| Missing setting | The live log says `Set the SECRET_KEY environment variable before starting TaskFlow.` | Add the missing setting in **Environment variables** |
| Sign-in rejected | The `azure/login` step says no matching federated identity was found | Make the subject in Azure match the repository, including the numeric IDs, capital letters and `production` environment |
| Region blocked | Azure refuses to create the plan because of a policy or a limit of 0 | Use another region from the subscription's allowed list |

We met two of these ourselves. We caused the bad image tag on purpose in Scenario D, and UAE North had a limit of 0 for our plan, so we moved to Malaysia West. [Azure setup](azure-setup.md) explains the settings, the sign-in and the regions.

![Azure log of the image that was not found](screenshots/scenario-d-azure-log.jpg)
