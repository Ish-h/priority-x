import traci

sumo_cmd = [
    "sumo-gui",
    "-c",
    "../network/fourway.sumocfg"
]

traci.start(sumo_cmd)

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()

    queues = {
        "N_in": 0,
        "S_in": 0,
        "E_in": 0,
        "W_in": 0
    }

    vehicles = traci.vehicle.getIDList()

    for vehicle in vehicles:

        road = traci.vehicle.getRoadID(vehicle)
        speed = traci.vehicle.getSpeed(vehicle)

        if road in queues and speed < 0.1:
            queues[road] += 1

    ns_queue = queues["N_in"] + queues["S_in"]
    ew_queue = queues["E_in"] + queues["W_in"]

    if ns_queue > ew_queue:
        decision = "NORTH/SOUTH priority"

    elif ew_queue > ns_queue:
        decision = "EAST/WEST priority"

    else:
        decision = "EQUAL"

    print(
        "QUEUES →",
        "North:", queues["N_in"],
        "| South:", queues["S_in"],
        "| East:", queues["E_in"],
        "| West:", queues["W_in"],
        "| Decision:", decision
    )

traci.close()

print("Queue detection completed.")