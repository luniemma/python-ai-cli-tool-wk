# BONUS — Using `oacli` for Kubernetes Diagnostics

While `oacli` is model-agnostic, it shines as a fast SRE assistant when paired with a local LLM. Here is how it helps diagnose cluster issues:

## Why it is useful

- Low latency: Local inference gives near-instant answers for tight on-call loops.
- Air-gapped friendly: Works without sending logs outside the cluster/network.
- Contextual prompts: You can stream logs or `kubectl describe` output straight into the model.

## Helpful additional features (future work)

- `oacli run -f FILE` — feed a log file or `kubectl` output directly.
- `--json` — return structured JSON for downstream tools.
- `oacli prompt --template kubectl_pod_crashloop` — prompt templates/snippets.
- `oacli kb add` — add your runbooks as local context documents.


## Simulated session

```
# Suspect CrashLoopBackOff in "payments" namespace
kubectl describe pod payments-api-7df6b8d9dd-abcde -n payments | oacli run -   --model llama3.1:8b   --system "You are a senior Kubernetes SRE. Be concise and actionable."   --temperature 0.1

#Model (streamed summary):
Likely CrashLoopBackOff due to container exit code 137 (OOMKilled).
Requests: 100Mi / Limits: 100Mi — memory limit equals request.
Recent logs show 'Java heap space'.

Suggested actions:
1) Increase memory limit to 512Mi; set -XX:MaxRAMPercentage=75 for JVM.
2) Add readinessProbe initialDelaySeconds=20.
3) Validate ConfigMap 'PAYMENTS_DB_URL'.

# Follow-up: generate a patch
echo 'Increase memory & probe' | oacli run -   --system "Given the earlier diagnosis, output a strategic kubectl patch for the deployment. YAML only."

# Model:
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-api
  namespace: payments
spec:
  template:
    spec:
      containers:
      - name: api
        resources:
          requests:
            memory: 256Mi
          limits:
            memory: 512Mi
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 20
          periodSeconds: 10
```
