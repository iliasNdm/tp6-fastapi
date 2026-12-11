terraform {
  required_version = ">= 1.9.0"

  # State persistant (partie 5.6) : rangé dans le Secret "tfstate-default-fastapi-state"
  # du projet indiqué par la variable d'environnement KUBE_NAMESPACE.
  backend "kubernetes" {
    secret_suffix = "fastapi-state"
    config_path   = "~/.kube/config"
  }

  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.33"
    }
  }
}

# Utilise le contexte courant du kubeconfig (celui écrit par le workflow).
# Pas de config_context figé : il ne correspondrait pas à votre compte.
provider "kubernetes" {
  config_path = "~/.kube/config"
}

# Valeur fournie par le workflow via TF_VAR_namespace_name
variable "namespace_name" {
  description = "Projet (namespace) OpenShift Developer Sandbox existant, ex. jdupont-dev"
  type        = string
}

resource "kubernetes_config_map" "app_config" {
  metadata {
    name      = "fastapi-config"
    namespace = var.namespace_name
  }

  data = {
    APP_NAME    = "fastapi-starter"
    ENVIRONMENT = "production"
  }
}
