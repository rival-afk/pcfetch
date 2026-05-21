from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Component:
    name: str
    price: float
    currency: str = "BYN"
    url: str = ""
    source: str = ""
    specs: dict = field(default_factory=dict)
    in_stock: bool = True
    fetched_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CPU(Component):
    cores: int = 0
    threads: int = 0
    base_clock: str = ""
    boost_clock: str = ""
    tdp: int = 0
    socket: str = ""
    cache: str = ""
    integrated_gpu: Optional[str] = None
    lithography: str = ""


@dataclass
class GPU(Component):
    vram: int = 0
    vram_type: str = ""
    core_clock: str = ""
    boost_clock: str = ""
    tdp: int = 0
    interface: str = ""
    cuda_cores: int = 0
    tensor_cores: int = 0
    rt_cores: int = 0


@dataclass
class RAM(Component):
    capacity: int = 0
    ram_type: str = ""
    speed: int = 0
    latency: str = ""
    voltage: str = ""
    modules_count: int = 1
    form_factor: str = "DIMM"


@dataclass
class Storage(Component):
    capacity_gb: int = 0
    storage_type: str = ""
    form_factor: str = ""
    interface: str = ""
    read_speed: int = 0
    write_speed: int = 0
    nvme_version: Optional[str] = None


@dataclass
class Motherboard(Component):
    socket: str = ""
    chipset: str = ""
    form_factor: str = ""
    ram_slots: int = 0
    max_ram: int = 0
    m2_slots: int = 0
    sata_ports: int = 0
    pcie_version: str = ""


@dataclass
class PSU(Component):
    wattage: int = 0
    efficiency_rating: str = ""
    modular: str = ""
    form_factor: str = "ATX"
    fan_size: int = 0


@dataclass
class Benchmark:
    name: str
    score: float
    unit: str = ""
    source: str = ""


@dataclass
class CpuBenchmark:
    model: str
    single_core: list[Benchmark] = field(default_factory=list)
    multi_core: list[Benchmark] = field(default_factory=list)
    gaming: Optional[float] = None
    productivity: Optional[float] = None


@dataclass
class GpuBenchmark:
    model: str
    fps_1080p: dict = field(default_factory=dict)
    fps_1440p: dict = field(default_factory=dict)
    fps_4k: dict = field(default_factory=dict)
    synthetic: list[Benchmark] = field(default_factory=list)


CATEGORY_MAP = {
    "cpu": CPU,
    "gpu": GPU,
    "ram": RAM,
    "storage": Storage,
    "motherboard": Motherboard,
    "psu": PSU,
}
