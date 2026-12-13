# Debian / Armbian 主机部署（eMMC 系统盘）

以下路径按源码放在 `/opt/r730xd-fan-web-src`。地址和 MAC 只写在主机的 `webapp/.env`。

1. 构建镜像（仓库根目录）：
   `docker build -f webapp/Dockerfile -t r730xd-fan-web:0.4.1-arm64-guard .`
2. 建网络（网桥名固定，防火墙按它匹配）：
   `docker network create --subnet 172.30.73.0/29 -o com.docker.network.bridge.name=br-r730fan r730xd-fan-control`
3. `webapp/` 下：按 `.env.example` 写 `.env`，并加上
   `COMPOSE_PROJECT_NAME=r730xd-fan-web`、
   `TELEMETRY_DB_PATH=/run/telemetry/telemetry.db`、
   `TELEMETRY_PERSIST_PATH=/data/telemetry.db`；
   复制本目录的 `compose.override.yaml`。
4. 出站限制：`r730fan-firewall` 装到 `/usr/local/sbin/`，`.service` 装到
   `/etc/systemd/system/`，然后 `systemctl enable --now r730fan-firewall`。
5. 监听地址如果是开机后才绑上的，设 `net.ipv4.ip_nonlocal_bind=1`。
6. 输入 iDRAC 密码并启动：`sh webapp/deploy/debian/set-idrac-password.sh`

限制：出站规则固定放行 `.env` 里的 `IDRAC_HOST`。iDRAC 换了地址后，按 MAC 自动发现
也连不过去，需要改 `.env` 并重新执行 `r730fan-firewall`。
