ARG BUILD_FROM
FROM ${BUILD_FROM}

ENV LANG=C.UTF-8

# Python und requests direkt aus den Alpine-Paketen (kein pip nötig)
RUN apk add --no-cache \
        python3 \
        py3-requests

# Python-App und s6-Service (run/finish)
COPY rootfs/ /
RUN chmod a+x /usr/bin/*.py \
        /etc/services.d/tibber_reading_uploader/run \
        /etc/services.d/tibber_reading_uploader/finish
