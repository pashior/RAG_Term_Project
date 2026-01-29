import sys, os, json
from datetime import datetime
from dataclasses import asdict

from interfaces.TraceObserver import TraceObserver
from tracing.TraceEvent import TraceEvent


class TracinglTraceSink(TraceObserver):
    baseLogDir: str

    def __init__(self, baseLogDir: str) -> None:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.baseLogDir = baseLogDir

        filename = f"run-{timestamp}.jsonl"
        self.logFilePath = os.path.join(baseLogDir, filename)

    def on_event(self, traceEvent: TraceEvent) -> None:
        try:
            event_dict = asdict(traceEvent)
            json_line = json.dumps(event_dict, ensure_ascii=False)

            with open(self.logFilePath, "a", encoding="utf-8") as writer:
                writer.write(json_line + "\n")

        except OSError as e:
            print(f"Error writing to JSONL trace file: {e}", file=sys.stderr)

        except TypeError as e:
            print(f"Error serializing event to JSON: {e}", file=sys.stderr)
