FROM rust:1.82-alpine AS builder
RUN apk add --no-cache musl-dev
WORKDIR /app
COPY Cargo.toml .
COPY src/ ./src/
RUN RUSTFLAGS="-C target-feature=+crt-static" cargo build --release

FROM scratch
COPY --from=builder /app/target/release/edge-capture-rust /edge-capture
USER 65532:65532
ENTRYPOINT ["/edge-capture"]