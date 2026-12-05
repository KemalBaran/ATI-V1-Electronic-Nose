"""STM32 UART ölçümlerini bilgisayar saatine göre dakikalık CSV'ye kaydeder."""

import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path


SENSORS = ("MQ-3", "MQ-4", "MQ-5", "MQ-135", "MQ-137")
LABELS = tuple(name.replace("-", "") for name in SENSORS) + ("Sıcaklık (°C)", "Nem (%)")
BME_LINE = re.compile(r"BME280: Sicaklik (-?\d+\.\d+) C, Nem (\d+\.\d+) %")
MQ_LINE = re.compile(
    r"Saat: [^|]+\| " + r" \| ".join(name + r": (\d+)" for name in SENSORS)
    + r"(?= \||$)"
)


def record(port, output, clock=datetime.now):
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["tarih_saat", "ornek_sayisi", *LABELS])
    output.flush()
    samples = []
    buffer = bytearray()
    while True:
        buffer.extend(port.read_until(b"\n", size=512))
        if not buffer.endswith(b"\n"):
            if len(buffer) > 1024:
                buffer.clear()
            continue
        line = buffer.decode("ascii", errors="replace").strip()
        match = MQ_LINE.match(line)
        buffer.clear()
        if not match:
            continue
        values = tuple(map(int, match.groups()))
        if any(value > 4095 for value in values):
            continue
        bme = BME_LINE.search(line)
        climate = tuple(map(float, bme.groups())) if bme else (None, None)
        samples.append(values + climate)
        if len(samples) == 6:
            stamp = clock().isoformat(sep=" ", timespec="seconds")
            means = [
                "" if None in channel else f"{sum(channel) / 6:.2f}".replace(".", ",")
                for channel in zip(*samples)
            ]
            writer.writerow([stamp, 6, *means])
            output.flush()
            print(stamp, *(f"{name}: {value or 'eksik'}" for name, value in zip(LABELS, means)),
                  sep=" | ", flush=True)
            samples.clear()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", default="COM12", help="STM32 seri portu (varsayılan COM12)")
    args = parser.parse_args()
    try:
        import serial
    except ImportError:
        parser.exit(1, "Önce py -m pip install pyserial komutunu çalıştırın.\n")
    folder = Path(sys.argv[0]).resolve().parent / "kayitlar"
    try:
        with serial.Serial(args.port, 115200, timeout=0.5) as port:
            folder.mkdir(exist_ok=True)
            path = folder / f"mq_{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
            with path.open("x", newline="", encoding="utf-8-sig") as output:
                print(f"Kayıt dosyası: {path}\nBitirmek için Ctrl+C.", flush=True)
                record(port, output)
    except KeyboardInterrupt:
        print("Kayıt sonlandırıldı.")
    except (OSError, serial.SerialException) as error:
        parser.exit(1, f"Kayıt hatası: {error}\n")


if __name__ == "__main__":
    main()
