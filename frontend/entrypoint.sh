#!/bin/sh
API_UPSTREAM="${API_UPSTREAM:-http://web-rvtools-backend:5050}"
sed "s|__API_UPSTREAM__|${API_UPSTREAM}|g" /tmp/proxy.conf.template \
  > /usr/local/apache2/conf/extra/proxy.conf
exec httpd-foreground
