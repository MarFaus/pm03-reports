#!/bin/bash
# ЛР 47, TC-002: сведения о сертификате, который отдаёт Nginx (только чтение)
IP=$(ip -4 -o addr show eth0 | awk '{print $4}' | cut -d/ -f1)
echo '$ openssl s_client -connect <IP VM>:443 -servername cloudapp.test -CAfile ca.crt </dev/null | grep -E "Verify return code"'
openssl s_client -connect "$IP:443" -servername cloudapp.test -CAfile /etc/cloud-application/pki/ca/ca.crt </dev/null 2>/dev/null | grep -E "Verify return code"
echo; echo '$ openssl s_client -connect <IP VM>:443 -servername cloudapp.test </dev/null | openssl x509 -noout -subject -issuer -enddate -ext subjectAltName'
openssl s_client -connect "$IP:443" -servername cloudapp.test </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -enddate -ext subjectAltName
