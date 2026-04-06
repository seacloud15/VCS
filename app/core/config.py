from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── MQTT ──────────────────────────────────────────────
    mqtt_broker_host: str = "localhost"
    mqtt_broker_port: int = 1883
    mqtt_tls_enabled: bool = False
    mqtt_username: str = ""
    mqtt_password: str = ""
    mqtt_client_id: str = "vcs-server"
    mqtt_ca_cert_path: str = ""
    mqtt_client_cert_path: str = ""
    mqtt_client_key_path: str = ""

    # ── VDA 5050 ──────────────────────────────────────────
    vda5050_interface_name: str = "vda5050"
    vda5050_major_version: str = "v3"

    # ── VCS Server ────────────────────────────────────────
    vcs_host: str = "0.0.0.0"
    vcs_port: int = 8080
    vcs_log_level: str = "info"

    # ── PostgreSQL ────────────────────────────────────────
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "vcs"
    db_user: str = "vcs"
    db_password: str = ""

    # ── Redis ─────────────────────────────────────────────
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = ""

    @property
    def mqtt_topic_prefix(self) -> str:
        return f"{self.vda5050_interface_name}/{self.vda5050_major_version}"

    def robot_topic(self, manufacturer: str, serial: str, topic: str) -> str:
        """vda5050/v3/{manufacturer}/{serial}/{topic}"""
        return f"{self.mqtt_topic_prefix}/{manufacturer}/{serial}/{topic}"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def redis_url(self) -> str:
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/0"
        return f"redis://{self.redis_host}:{self.redis_port}/0"


settings = Settings()
