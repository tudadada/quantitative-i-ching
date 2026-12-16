"""Prometheus HTTP API Connector (36 node_exporter metrics) + SMD / Realistic Replay Source."""

from typing import Any, Dict, List, Optional, Tuple
import os
import numpy as np
import requests

from core.engine_v3 import AxisBounds, CouplingMode, FuzzyHypercubeEngine, HierarchicalHypercubeNetwork, PolarityMode

# 36 standard node_exporter metrics grouped into 6 logical SRE subsystems (6 axes each)
DEFAULT_PROMETHEUS_SUBSYSTEMS: List[Dict[str, Any]] = [
    {
        "name": "1. CPU & Scheduler",
        "axes": [
            ("CPU User %", '100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle",instance="$INSTANCE"}[1m])))', 0.0, 100.0, 15.0, PolarityMode.OneSidedHigh),
            ("CPU System %", '100 * avg(rate(node_cpu_seconds_total{mode="system",instance="$INSTANCE"}[1m]))', 0.0, 50.0, 10.0, PolarityMode.OneSidedHigh),
            ("CPU IOWait %", '100 * avg(rate(node_cpu_seconds_total{mode="iowait",instance="$INSTANCE"}[1m]))', 0.0, 40.0, 8.0, PolarityMode.OneSidedHigh),
            ("CPU Steal %", '100 * avg(rate(node_cpu_seconds_total{mode="steal",instance="$INSTANCE"}[1m]))', 0.0, 20.0, 5.0, PolarityMode.OneSidedHigh),
            ("Load1 / Core", 'node_load1{instance="$INSTANCE"} / count(node_cpu_seconds_total{mode="idle",instance="$INSTANCE"})', 0.0, 4.0, 0.8, PolarityMode.OneSidedHigh),
            ("Context Switches/s", 'rate(node_context_switches_total{instance="$INSTANCE"}[1m])', 0.0, 100000.0, 20000.0, PolarityMode.OneSidedHigh),
        ],
    },
    {
        "name": "2. Memory & Swap",
        "axes": [
            ("Mem Used %", '100 * (1 - node_memory_MemAvailable_bytes{instance="$INSTANCE"} / node_memory_MemTotal_bytes{instance="$INSTANCE"})', 10.0, 98.0, 10.0, PolarityMode.OneSidedHigh),
            ("Mem Available GB", 'node_memory_MemAvailable_bytes{instance="$INSTANCE"} / 1073741824', 0.5, 64.0, 4.0, PolarityMode.OneSidedLow),
            ("Swap Used %", '100 * (1 - node_memory_SwapFree_bytes{instance="$INSTANCE"} / clamp_min(node_memory_SwapTotal_bytes{instance="$INSTANCE"}, 1))', 0.0, 80.0, 10.0, PolarityMode.OneSidedHigh),
            ("Major Page Faults/s", 'rate(node_vmstat_pgmajfault{instance="$INSTANCE"}[1m])', 0.0, 200.0, 40.0, PolarityMode.OneSidedHigh),
            ("Dirty Pages MB", 'node_memory_Dirty_bytes{instance="$INSTANCE"} / 1048576', 0.0, 1024.0, 200.0, PolarityMode.OneSidedHigh),
            ("Slab Unreclaim MB", 'node_memory_SUnreclaim_bytes{instance="$INSTANCE"} / 1048576', 50.0, 4096.0, 250.0, PolarityMode.OneSidedHigh),
        ],
    },
    {
        "name": "3. Disk & Storage I/O",
        "axes": [
            ("Disk Util %", '100 * max(rate(node_disk_io_time_seconds_total{instance="$INSTANCE"}[1m]))', 0.0, 100.0, 20.0, PolarityMode.OneSidedHigh),
            ("Disk Read Latency ms", '1000 * max(rate(node_disk_read_time_seconds_total{instance="$INSTANCE"}[1m]) / clamp_min(rate(node_disk_reads_completed_total{instance="$INSTANCE"}[1m]), 0.01))', 0.0, 100.0, 20.0, PolarityMode.OneSidedHigh),
            ("Disk Write Latency ms", '1000 * max(rate(node_disk_write_time_seconds_total{instance="$INSTANCE"}[1m]) / clamp_min(rate(node_disk_writes_completed_total{instance="$INSTANCE"}[1m]), 0.01))', 0.0, 100.0, 20.0, PolarityMode.OneSidedHigh),
            ("Disk Queue Depth", 'max(node_disk_io_now{instance="$INSTANCE"})', 0.0, 32.0, 6.0, PolarityMode.OneSidedHigh),
            ("Root FS Used %", '100 * (1 - node_filesystem_avail_bytes{mountpoint="/",instance="$INSTANCE"} / node_filesystem_size_bytes{mountpoint="/",instance="$INSTANCE"})', 10.0, 95.0, 5.0, PolarityMode.OneSidedHigh),
            ("Inode Free %", '100 * (node_filesystem_files_free{mountpoint="/",instance="$INSTANCE"} / node_filesystem_files{mountpoint="/",instance="$INSTANCE"})', 5.0, 100.0, 5.0, PolarityMode.OneSidedLow),
        ],
    },
    {
        "name": "4. Network Inbound",
        "axes": [
            ("Net RX Mbps", '8 * sum(rate(node_network_receive_bytes_total{device!="lo",instance="$INSTANCE"}[1m])) / 1e6', 0.0, 1000.0, 150.0, PolarityMode.OneSidedHigh),
            ("Net RX Packets/s", 'sum(rate(node_network_receive_packets_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 200000.0, 30000.0, PolarityMode.OneSidedHigh),
            ("Net RX Drops/s", 'sum(rate(node_network_receive_drop_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 50.0, 10.0, PolarityMode.OneSidedHigh),
            ("Net RX Errors/s", 'sum(rate(node_network_receive_errs_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 20.0, 5.0, PolarityMode.OneSidedHigh),
            ("SoftIRQ NET_RX/s", 'sum(rate(node_softnet_processed_total{instance="$INSTANCE"}[1m]))', 0.0, 100000.0, 20000.0, PolarityMode.OneSidedHigh),
            ("Softnet Dropped/s", 'sum(rate(node_softnet_dropped_total{instance="$INSTANCE"}[1m]))', 0.0, 20.0, 5.0, PolarityMode.OneSidedHigh),
        ],
    },
    {
        "name": "5. Network Outbound",
        "axes": [
            ("Net TX Mbps", '8 * sum(rate(node_network_transmit_bytes_total{device!="lo",instance="$INSTANCE"}[1m])) / 1e6', 0.0, 1000.0, 150.0, PolarityMode.OneSidedHigh),
            ("Net TX Packets/s", 'sum(rate(node_network_transmit_packets_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 200000.0, 30000.0, PolarityMode.OneSidedHigh),
            ("Net TX Drops/s", 'sum(rate(node_network_transmit_drop_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 50.0, 10.0, PolarityMode.OneSidedHigh),
            ("Net TX Errors/s", 'sum(rate(node_network_transmit_errs_total{device!="lo",instance="$INSTANCE"}[1m]))', 0.0, 20.0, 5.0, PolarityMode.OneSidedHigh),
            ("TCP Retrans Segs/s", 'rate(node_netstat_Tcp_RetransSegs{instance="$INSTANCE"}[1m])', 0.0, 100.0, 20.0, PolarityMode.OneSidedHigh),
            ("TCP OutRsts/s", 'rate(node_netstat_Tcp_OutRsts{instance="$INSTANCE"}[1m])', 0.0, 50.0, 10.0, PolarityMode.OneSidedHigh),
        ],
    },
    {
        "name": "6. System & TCP Sockets",
        "axes": [
            ("TCP Established", 'node_netstat_Tcp_CurrEstab{instance="$INSTANCE"}', 0.0, 10000.0, 1500.0, PolarityMode.OneSidedHigh),
            ("Sockets TIME_WAIT", 'node_sockstat_TCP_tw{instance="$INSTANCE"}', 0.0, 5000.0, 800.0, PolarityMode.OneSidedHigh),
            ("Open File Descriptors", 'node_filefd_allocated{instance="$INSTANCE"}', 100.0, 50000.0, 5000.0, PolarityMode.OneSidedHigh),
            ("Procs Running", 'node_procs_running{instance="$INSTANCE"}', 0.0, 64.0, 12.0, PolarityMode.OneSidedHigh),
            ("Procs Blocked", 'node_procs_blocked{instance="$INSTANCE"}', 0.0, 16.0, 4.0, PolarityMode.OneSidedHigh),
            ("Entropy Available", 'node_entropy_available_bits{instance="$INSTANCE"}', 128.0, 4096.0, 500.0, PolarityMode.OneSidedLow),
        ],
    },
]


def build_default_network(coupling_mode: CouplingMode = CouplingMode.StructuralPriorBlend) -> HierarchicalHypercubeNetwork:
    names = [sub["name"] for sub in DEFAULT_PROMETHEUS_SUBSYSTEMS]
    engines = []
    for sub in DEFAULT_PROMETHEUS_SUBSYSTEMS:
        axes = [
            AxisBounds(name=ax[0], min_val=ax[2], max_val=ax[3], max_rate=ax[4], polarity=ax[5])
            for ax in sub["axes"]
        ]
        engines.append(FuzzyHypercubeEngine(axes, coupling_mode=coupling_mode))
    return HierarchicalHypercubeNetwork(names, engines)


class PrometheusTelemetrySource:
    """Queries a live Prometheus HTTP server for 36 metrics per instance."""

    def __init__(self, base_url: str, instance: str, timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
        self.instance = instance
        self.timeout = timeout

    def _query_scalar(self, promql: str) -> float:
        q = promql.replace("$INSTANCE", self.instance)
        try:
            resp = requests.get(f"{self.base_url}/api/v1/query", params={"query": q}, timeout=self.timeout)
            resp.raise_for_status()
            payload = resp.json()
            results = payload.get("data", {}).get("result", [])
            if not results:
                return float("nan")
            return float(results[0]["value"][1])
        except Exception:
            return float("nan")

    def fetch_tick(self) -> np.ndarray:
        matrix = np.full((6, 6), np.nan, dtype=float)
        for k, sub in enumerate(DEFAULT_PROMETHEUS_SUBSYSTEMS):
            for i, ax in enumerate(sub["axes"]):
                matrix[k, i] = self._query_scalar(ax[1])
        return matrix


class ReplayTelemetrySource:
    """Replays real SMD server telemetry or simulates realistic multi-fault server telemetry."""

    def __init__(self, smd_train_path: Optional[str] = None, smd_test_path: Optional[str] = None, smd_label_path: Optional[str] = None):
        self.mode = "synthetic"
        self.tick_idx = 0
        self.train_data: Optional[np.ndarray] = None
        self.test_data: Optional[np.ndarray] = None
        self.test_labels: Optional[np.ndarray] = None
        self.injected_fault: Optional[str] = None

        if smd_train_path and smd_test_path and os.path.exists(smd_train_path) and os.path.exists(smd_test_path):
            self.train_data = np.loadtxt(smd_train_path, delimiter=",")[:, :36]
            self.test_data = np.loadtxt(smd_test_path, delimiter=",")[:, :36]
            if smd_label_path and os.path.exists(smd_label_path):
                self.test_labels = np.loadtxt(smd_label_path, delimiter=",")
            self.mode = "smd"
            # Jump slightly before first anomaly for exciting interactive demo if available
            if self.test_labels is not None:
                anom_idx = np.where(self.test_labels == 1)[0]
                if len(anom_idx) > 0:
                    self.tick_idx = max(0, int(anom_idx[0]) - 25)

    def build_calibrated_network(self) -> HierarchicalHypercubeNetwork:
        if self.mode == "smd" and self.train_data is not None:
            names = [sub["name"] for sub in DEFAULT_PROMETHEUS_SUBSYSTEMS]
            engines = []
            for k in range(6):
                sl = slice(k * 6, (k + 1) * 6)
                tr_k = self.train_data[:, sl]
                mean_k = tr_k.mean(axis=0)
                std_k = np.maximum(tr_k.std(axis=0), 1e-4)
                dtr_k = np.zeros_like(tr_k)
                dtr_k[1:] = tr_k[1:] - tr_k[:-1]
                mr_k = np.maximum(np.max(np.abs(dtr_k), axis=0) * 2.8, 1e-4)
                axes = [
                    AxisBounds(
                        name=DEFAULT_PROMETHEUS_SUBSYSTEMS[k]["axes"][i][0],
                        min_val=float(mean_k[i] - 3.5 * std_k[i]),
                        max_val=float(mean_k[i] + 3.5 * std_k[i]),
                        max_rate=float(mr_k[i]),
                        polarity=PolarityMode.Symmetric,
                    )
                    for i in range(6)
                ]
                eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
                step = max(1, len(tr_k) // 1500)
                eng.auto_tune_from_history(tr_k[::step], dtr_k[::step], epochs=25)
                engines.append(eng)
            return HierarchicalHypercubeNetwork(names, engines)

        return build_default_network()

    def inject_fault(self, fault_type: Optional[str]) -> None:
        self.injected_fault = fault_type

    def next_tick(self) -> Tuple[np.ndarray, int]:
        if self.mode == "smd" and self.test_data is not None:
            idx = self.tick_idx % len(self.test_data)
            row = self.test_data[idx].reshape(6, 6)
            lbl = int(self.test_labels[idx]) if self.test_labels is not None else 0
            self.tick_idx += 1
            return row, lbl

        # Synthetic realistic baseline matching DEFAULT_PROMETHEUS_SUBSYSTEMS
        rng = np.random.default_rng(1000 + self.tick_idx)
        base = np.array([
            [22.0, 6.0, 2.0, 0.5, 0.65, 18000.0],
            [42.0, 38.0, 2.0, 4.0, 80.0, 450.0],
            [18.0, 3.5, 4.2, 1.0, 48.0, 88.0],
            [140.0, 28000.0, 0.2, 0.0, 15000.0, 0.1],
            [120.0, 25000.0, 0.1, 0.0, 3.0, 0.5],
            [850.0, 220.0, 4500.0, 3.0, 0.0, 2600.0],
        ], dtype=float)
        noise = np.array([
            [2.5, 0.8, 0.4, 0.1, 0.08, 1200.0],
            [1.5, 0.9, 0.2, 1.0, 12.0, 15.0],
            [3.0, 0.6, 0.7, 0.3, 0.2, 0.2],
            [18.0, 2500.0, 0.1, 0.0, 1200.0, 0.05],
            [15.0, 2200.0, 0.1, 0.0, 0.8, 0.1],
            [70.0, 30.0, 150.0, 0.8, 0.0, 120.0],
        ], dtype=float)
        mat = base + rng.normal(0.0, 1.0, size=(6, 6)) * noise
        lbl = 0
        if self.injected_fault == "disk_saturation":
            mat[2] = [96.0, 88.0, 92.0, 29.0, 92.0, 10.0]
            mat[0, 2] = 34.0  # IOWait spikes too
            mat[5, 4] = 13.0  # Procs blocked
            lbl = 1
        elif self.injected_fault == "ddos_network_storm":
            mat[3] = [880.0, 175000.0, 38.0, 9.0, 88000.0, 14.0]
            mat[5, 0] = 8900.0
            mat[5, 1] = 4200.0
            lbl = 1
        elif self.injected_fault == "memory_leak_oom":
            mat[1] = [95.5, 1.2, 65.0, 165.0, 780.0, 3200.0]
            lbl = 1
        self.tick_idx += 1
        return np.maximum(mat, 0.0), lbl
