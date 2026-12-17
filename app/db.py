import os

import boto3
from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL

# Amazon RDS certificate bundle. IAM database authentication requires TLS.
RDS_CA_BUNDLE = os.environ.get("RDS_CA_BUNDLE", "global-bundle.pem")


def get_url():
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    return URL.create(
        "mysql+pymysql",
        username=os.environ["MYSQL_USER"],
        host=os.environ["MYSQL_HOST"],
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        database=os.environ["MYSQL_DATABASE"],
    )


def get_engine():
    url = get_url()
    if str(url).startswith("sqlite"):
        return create_engine(url)

    # Local development with a plain password, for example a MySQL container.
    if os.environ.get("MYSQL_PASSWORD"):
        return create_engine(
            url.set(password=os.environ["MYSQL_PASSWORD"]),
            connect_args={"connect_timeout": 120},
        )

    # IAM database authentication: the AWS credentials of the runtime sign a
    # token that is valid for 15 minutes. No password is stored anywhere.
    engine = create_engine(url, connect_args={"connect_timeout": 120, "ssl": {"ca": RDS_CA_BUNDLE}})
    rds = boto3.client("rds", region_name=os.environ.get("AWS_REGION", "us-east-1"))

    @event.listens_for(engine, "do_connect")
    def provide_token(dialect, conn_rec, cargs, cparams):
        cparams["password"] = rds.generate_db_auth_token(
            DBHostname=cparams["host"], Port=int(cparams.get("port", 3306)), DBUsername=cparams["user"]
        )

    return engine
