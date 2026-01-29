from __future__ import annotations

import argparse

from app.RagApp import RagApp
from model.ConfigLoader import ConfigLoader


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="rag", description="RAG v2: ingest -> retrieve -> rerank -> answer")
    p.add_argument("--config", required=True, help="Path to YAML config")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ingest", help="One-time document ingestion and index build")

    q = sub.add_parser("ask", help="Ask a question using the persisted index")
    q.add_argument("--q", required=True, help="User question")

    return p


def main() -> None:
    args = build_parser().parse_args()
    config = ConfigLoader().load_config(args.config)

    if args.cmd == "ingest":
        chunks_path, index_path = RagApp.ingest(config)
        print(f"Ingestion complete.\n- chunks: {chunks_path}\n- index: {index_path}")
        return

    if args.cmd == "ask":
        answer = RagApp.ask(config, args.q)
        print(answer)
        return


if __name__ == "__main__":
    main()
