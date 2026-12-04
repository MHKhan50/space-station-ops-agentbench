SCENARIOS = {
    "power_shortfall": {
        "title": "Power generation shortfall",
        "description": "Synthetic reduction in available electrical power.",
        "resources": {"power": 62, "water": 78, "oxygen": 91, "cargo": 55},
        "limits": {"power": 70, "water": 30, "oxygen": 60},
        "collaboration": "Pakistan-Tiangong payload collaboration scenario",
    },
    "cargo_delay": {
        "title": "Cargo resupply delay",
        "description": "Synthetic delay affecting planned cargo availability.",
        "resources": {"power": 88, "water": 66, "oxygen": 89, "cargo": 28},
        "limits": {"power": 40, "water": 30, "oxygen": 60},
        "collaboration": "International payload coordination scenario",
    },
    "water_reserve": {
        "title": "Water reserve pressure",
        "description": "Synthetic decline in available water reserves.",
        "resources": {"power": 82, "water": 24, "oxygen": 87, "cargo": 60},
        "limits": {"power": 40, "water": 35, "oxygen": 60},
        "collaboration": "General station resource-management scenario",
    },
    "equipment_fault": {
        "title": "Non-critical equipment fault",
        "description": "Synthetic fault requiring isolation and maintenance planning.",
        "resources": {"power": 79, "water": 74, "oxygen": 88, "cargo": 48},
        "limits": {"power": 40, "water": 30, "oxygen": 60},
        "collaboration": "Research equipment maintenance scenario",
    },
    "crew_workload": {
        "title": "Elevated crew workload",
        "description": "Synthetic workload increase requiring schedule adjustment.",
        "resources": {"power": 90, "water": 81, "oxygen": 92, "cargo": 50},
        "limits": {"power": 40, "water": 30, "oxygen": 60},
        "collaboration": "Crew scheduling and payload prioritisation scenario",
    },
}
STATIONS = {
    "iss": {"name": "International Space Station", "context": "International partnership"},
    "tiangong": {"name": "Tiangong Space Station", "context": "China space programme"},
}
