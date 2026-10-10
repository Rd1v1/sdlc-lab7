FROM debian:bookworm-slim@sha256:3783cc01769c7b2b1b83a5c5ad96c815348e28ed7da68e2e3687004faa906251
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /model
COPY model/reproducer.c ./
RUN gcc -Wall -Wextra -Werror reproducer.c -o model
USER 10001:10001
CMD ["/model/model"]
