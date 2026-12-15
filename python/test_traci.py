import traci

sumo_cmd = [
    "sumo-gui",
    "-c",
    "../network/fourway.sumocfg"
]

traci.start(sumo_cmd)

while traci.simulation.getMinExpectedNumber() > 0:

    traci.simulationStep()

    north = 0
    south = 0
    east = 0
    west = 0

    vehicles = traci.vehicle.getIDList()

    for vehicle in vehicles:

        road = traci.vehicle.getRoadID(vehicle)

        if road == "N_in":
            north += 1

        elif road == "S_in":
            south += 1

        elif road == "E_in":
            east += 1

        elif road == "W_in":
            west += 1

    print(
        "North:", north,
        "| South:", south,
        "| East:", east,
        "| West:", west
    )

traci.close()

print("Simulation finished successfully")