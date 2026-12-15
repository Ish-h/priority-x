# Priority X

Traffic simulation of a four-way intersection built with SUMO and Python
(TraCI). The controllers read queue lengths from each approach and adjust green
time, and one controller gives priority to approaching emergency vehicles.

## Requirements

- SUMO, with `sumo-gui` on your PATH
- Python 3.9 or newer
- TraCI, which ships with SUMO. Add `%SUMO_HOME%\tools` to `PYTHONPATH`, or set
  `SUMO_HOME` and let SUMO's `start-commandline.bat` handle it.

## Layout

```
network/   SUMO files: nodes, edges, net, routes, configs, view settings
python/    controllers and test scripts
grid.py    separate script, unrelated to the simulation
project.docx   written report
```

The network has one traffic light, `J`, with four phases:

| Phase | State |
|---|---|
| 0 | North/South green |
| 1 | North/South yellow |
| 2 | East/West green |
| 3 | East/West yellow |

## Running

The scripts open the network with a relative path (`../network/...`), so run
them from the `python` folder:

```powershell
cd python
python adaptive_controller.py
```

| Script | What it does |
|---|---|
| `adaptive_controller.py` | Counts queued vehicles on N/S and E/W during green and extends or shortens the phase |
| `adaptive_heavy.py` | Same logic against the heavy traffic routes |
| `queue_detector.py` | Prints per-approach queue counts each step |
| `emergency_priority.py` | Holds green for the approach of an ambulance, fire truck or police vehicle |
| `check_traffic_light.py` | Prints the programs and phases of every traffic light |
| `test_traci.py` | Minimal TraCI connection test |
| `test_emergency.py` | Runs the emergency scenario |

## Route files

`fourway.rou.xml` and `fourway.sumocfg` are the default scenario.
`heavy_traffic.rou.xml` and `heavy_traffic.sumocfg` raise demand and add
emergency vehicles.

## License

MIT. See `LICENSE`.
