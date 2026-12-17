# Database Migrations from GitHub Actions on a Private Aurora Database With AWS CodeBuild

**Author:** Carlos Biagolini-Jr.

**LinkedIn:** [https://www.linkedin.com/in/biagolini/](https://www.linkedin.com/in/biagolini/)

**Medium:** [https://medium.com/@biagolini](https://medium.com/@biagolini)

**Companion article:** [https://medium.com/@biagolini/122cd79da77a](https://medium.com/@biagolini/122cd79da77a)

> **Didactic notice:** This project was developed as a practical example to accompany a blog post. It illustrates concepts clearly, not necessarily in the most production-ready way. It is released under the [MIT License](./LICENSE), with no warranties.

## Overview

A small Flask API with two tables (`customers` and `orders`) whose schema is versioned with [Alembic](https://alembic.sqlalchemy.org/). The GitHub Actions pipeline builds the API image on a GitHub-hosted runner and applies the migration on an AWS CodeBuild runner that lives inside the VPC of a private Amazon Aurora MySQL database.

## Layout

```text
.github/workflows/pipeline.yml   build job (GitHub-hosted) and migrate job (CodeBuild in the VPC)
app/                             Flask API, SQLAlchemy models, and database connection
migrations/                      Alembic environment and versions
Dockerfile                       API image
requirements.txt                 Python dependencies
```

## Database access

The `migrate` job connects with [IAM database authentication](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.IAMDBAuth.html). The service role of the CodeBuild runner signs a token that is valid for 15 minutes, so the repository stores no database password.

| Repository variable | Value |
|---|---|
| `MYSQL_HOST` | Aurora writer endpoint |
| `MYSQL_DATABASE` | `appdb` |
| `MYSQL_USER` | `migrator`, a MySQL user created with `AWSAuthenticationPlugin` |

The `runs-on` label of the `migrate` job must contain the name of your CodeBuild runner project: `codebuild-<project-name>-${{ github.run_id }}-${{ github.run_attempt }}`.
