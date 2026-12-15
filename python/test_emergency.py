
import traci

sumo_cmd = [
    "sumo-gui",
    "-c",
    "../network/heavy_traffic.sumocfg"
]

traci.start(sumo_cmd)

print("\nEmergency vehicle detection test started.")

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

    for vehicle in traci.vehicle.getIDList():
        vehicle_type = traci.vehicle.getTypeID(vehicle)

        if vehicle_type in ["ambulance", "firetruck", "police"]:
            print(
                "Time:", traci.simulation.getTime(),
                "| Emergency vehicle:", vehicle,
                "| Type:", vehicle_type,
                "| Road:", traci.vehicle.getRoadID(vehicle),
                "| Speed:", round(traci.vehicle.getSpeed(vehicle), 2)
            )

traci.close()
print("\nEmergency vehicle detection test completed.")
