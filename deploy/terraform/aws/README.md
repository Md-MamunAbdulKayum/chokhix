# AWS (Terraform) deployment

Terraform configuration for deploying Chokhix on AWS will live here.

Planned contents:

- Container runtime (ECS Fargate or EKS), load balancer, and DNS/TLS
- Managed PostgreSQL (RDS) for persistence
- Secrets via AWS Secrets Manager / SSM Parameter Store, mapped to `CHOKHIX_*`
- Network and security groups with least-privilege defaults
- `*.tfvars.example` templates (never commit real `*.tfvars`)

Not implemented yet. Local (`uvicorn`) and Docker Compose are the currently
supported targets.
