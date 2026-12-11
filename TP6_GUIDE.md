# TP6 – Guide pas à pas

Ces fichiers sont dans leur **état final**. Copiez-les à la racine de votre dépôt du TP5 (à côté de `app/`, `tests/` et `requirements.txt`).

Partout, remplacez :
- `VOTRE_USER_DOCKERHUB` dans `k8s/deployment.yml` par votre identifiant Docker Hub (sur le robot, le CD remplace de toute façon la ligne par l'image du commit) ;
- `<NAMESPACE>` dans les commandes par votre projet, par ex. `jdupont-dev`.

Le nom du projet **n'est écrit dans aucun fichier**. Il vient de la variable GitHub `OPENSHIFT_NAMESPACE`.

---

## Ce qui reste à faire vous-même (comptes et secrets)

1. Créez les comptes Docker Hub et Red Hat Developer Sandbox, et générez le token Docker Hub (Read & Write).
2. Lancez la commande `oc login --token=... --server=...` copiée depuis la console, puis exportez le kubeconfig :
   ```bash
   oc whoami && oc project
   oc config view --minify --raw > kubeconfig-ci.yaml
   ```
3. Créez les secrets **sans jamais afficher le token**, avec la CLI GitHub (`gh auth login` au préalable) :
   ```bash
   gh api -X PUT repos/{owner}/{repo}/environments/production   # crée l'environment
   gh secret set DOCKERHUB_USERNAME --env production --body "votre_user"
   gh secret set DOCKERHUB_TOKEN    --env production            # collez le token quand c'est demandé
   gh secret set KUBECONFIG_CONTENT --env production < kubeconfig-ci.yaml
   gh variable set OPENSHIFT_NAMESPACE --body "<NAMESPACE>"
   gh secret list --env production && gh variable list           # vérification 1.4
   ```
   Vous pouvez aussi passer par Settings → Environments dans l'interface web, comme dans l'énoncé.
4. Sur hub.docker.com, vérifiez que le dépôt `fastapi-app` est **Public** (après le premier push d'image).

---

## Ordre des commits (pour suivre le TP étape par étape)

| Partie | Ce que vous poussez | Ce que vous vérifiez |
|---|---|---|
| 2 | `Dockerfile`, `.gitignore` | `docker build -t fastapi-app:local .` puis `docker run --rm -p 8000:8000 fastapi-app:local` |
| 3 | `ci.yml`, `terraform/main.tf`, `k8s/deployment.yml`, `k8s/service.yml` | CI : 4 jobs verts |
| 4 | `cd.yml` **avec seulement le job `docker-build-push`** (supprimez provisoirement les deux autres jobs) | Docker Hub : tags `latest` + SHA court |
| 5.3–5.5 | Ajoutez le job `terraform-infra` ; dans `main.tf`, **mettez le bloc `backend "kubernetes"` en commentaire** | 1er run : `1 added` ; « Re-run all jobs » : `already exists` |
| 5.6 | `oc delete configmap fastapi-config -n <NAMESPACE>`, puis décommentez le backend et poussez | `oc get secrets -n <NAMESPACE> \| grep tfstate` ; 2 re-runs avec `No changes` |
| 6 | Ajoutez le job `k8s-deploy` (sans l'étape URL ni le retour arrière) | `successfully rolled out` ; `oc get deployment,pods,svc` |
| 7.1 | `k8s/route.yml` **avec le bloc `tls` en commentaire**, et l'étape « Afficher l'URL publique » | http://HOST/docs OK, https://HOST/docs → *Application is not available* |
| 7.2 | Décommentez le bloc `tls` | cadenas HTTPS, http redirige vers https |
| 7 (fin) | Ajoutez la route `/medicine` (ci-dessous) | la nouvelle route est en ligne après le CD |
| 8 | Expériences A et B (ci-dessous) | tableau avant/après |
| 9 | Faute `app.mainn:app` dans le Dockerfile, puis `git revert HEAD` ; enfin l'étape de retour arrière automatique | pod en CrashLoopBackOff, application toujours disponible |

---

## Route `/medicine` (fin de partie 7)

Dans `app/main.py` :
```python
@app.get("/medicine")
def medicine():
    return {"medicines": ["Paracetamol", "Ibuprofen", "Amoxicillin"]}
```
Dans `tests/test_endpoints.py` (pour garder la CI verte et tester la nouvelle route) :
```python
def test_medicine():
    r = client.get("/medicine")
    assert r.status_code == 200
    assert "medicines" in r.json()
```
Vérification : `curl https://<HOST>/medicine`, et la route apparaît dans `/docs`.

---

## Partie 8 – commandes du relevé avant/après

```bash
curl -s https://<HOST>/
oc get deployment fastapi-deployment -n <NAMESPACE> -o jsonpath='{.spec.template.spec.containers[0].image}'; echo
oc get pods -n <NAMESPACE>
oc rollout history deployment/fastapi-deployment -n <NAMESPACE>
oc get pods -n <NAMESPACE> -w        # à laisser tourner dans un 2e terminal
```

- **Expérience A** : changez le message de `/` dans `app/main.py` **sans** toucher au test, et poussez. La CI est rouge et le CD est *skipped*. Corrigez ensuite `test_root_message`, et poussez : la CI et le CD passent au vert.
- **Expérience B** : dans `main.tf`, remplacez `APP_NAME    = "fastapi-starter"` par `APP_NAME    = "api-<prénom>"`, en gardant 4 espaces avant `=` pour que `fmt -check` passe. Le plan doit afficher `1 to change`. Vérifiez ensuite avec `curl -s https://<HOST>/openapi.json | head -c 200`.

---

## Écarts par rapport à l'énoncé (déjà corrigés dans ces fichiers)

| Problème dans l'énoncé | Correction |
|---|---|
| `ci.yml` annonce 4 jobs mais n'en fournit que 2 | Ajout de `terraform-validate` (`fmt -check`, `init -backend=false`, `validate`) et de `k8s-validate` (kubeconform, la Route OpenShift étant ignorée faute de schéma) |
| `main.tf` fige `config_context` et le projet `mrlabied-dev` | Le provider utilise le contexte courant du kubeconfig ; le projet vient de `TF_VAR_namespace_name` |
| `insecure = true` dans le provider | Retiré : avec un kubeconfig qui contient un certificat d'autorité, cette option peut provoquer une erreur, et elle désactive la vérification TLS |
| Le job Terraform ne définit pas `TF_VAR_namespace_name` / `KUBE_NAMESPACE` | Ajoutés dans `env:` |
| `terraform init` s'exécute avant l'écriture du kubeconfig | Ordre inversé : le backend `kubernetes` a besoin du cluster dès l'`init` |
| `-n mrlabied-dev` écrit en dur dans le job de déploiement, `$NAMESPACE` jamais défini | `NAMESPACE` défini au niveau du workflow à partir de `vars.OPENSHIFT_NAMESPACE` |
| `kubectl apply` remet `:latest`, puis `set image` déclenche un 2e déploiement | L'image du commit est injectée avec `sed` avant l'`apply` : une seule révision par commit (c'est ce que décrit le texte de la 6.3) |
| `echo "${{ secrets.KUBECONFIG_CONTENT }}"` casse si le contenu contient des guillemets | Le secret passe par une variable d'environnement, puis `printf` |
| Les jobs 2 et 3 récupèrent le dernier commit de `main`, pas celui testé | `ref: head_sha` dans les 3 jobs, plus un bloc `concurrency` pour que deux déploiements ne se chevauchent pas |
| Le retour arrière auto (9.4) se déclencherait même si l'échec a lieu avant l'`apply` | Condition `failure() && steps.apply.outcome == 'success'` |
