# お名前.com RSプランで利用できる PHP 8.5 系の最新安定パッチ。
# PHP 本家の最新安定系列は 8.6 だが、RSプランの公式対応は 8.5 まで（2026-12-08 確認）。
# digest は library/php:8.5.13-apache のマニフェスト一覧（2026-11-26 公開）。
FROM php:8.5.13-apache@sha256:256c25149bca6639f538ece3c5dda90684409227dec546b87ca174950569b8f1

COPY docker/apache/000-default.conf /etc/apache2/sites-available/000-default.conf
COPY docker/php/conf.d/zz-local.ini /usr/local/etc/php/conf.d/zz-local.ini

# ディレクトリ一覧を出さない。日本語メール用の mbstring は RSプランでも利用できる。
# rewrite は /api/contact だけを Slim へ渡す。
RUN apt-get update \
    && apt-get install -y --no-install-recommends libonig-dev \
    && printf '%s\n' 'ServerName localhost' > /etc/apache2/conf-available/servername.conf \
    && a2enconf servername \
    && a2enmod rewrite \
    && docker-php-ext-install mbstring \
    && a2dismod -f autoindex \
    && rm -rf /var/lib/apt/lists/* /var/www/html/*
