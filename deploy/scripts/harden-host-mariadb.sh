#!/usr/bin/env bash
# Bind CloudPanel/host MariaDB to localhost only (ERPNext uses Docker DB).
set -euo pipefail
CNF=/etc/mysql/mariadb.conf.d/99-bind-localhost.cnf
cat > "$CNF" <<'C'
[mysqld]
bind-address = 127.0.0.1
C
systemctl restart mariadb || systemctl restart mysql
ss -lntp | grep 3306 || true
echo "Host MariaDB should now listen on 127.0.0.1 only."
