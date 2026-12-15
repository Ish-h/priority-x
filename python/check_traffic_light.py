
import traci

sumo_cmd = [
    "sumo-gui",
    "-c",
    "../network/heavy_traffic.sumocfg"
]

traci.start(sumo_cmd)

print("\nTraffic light check started.")

print("Traffic light IDs:", traci.trafficlight.getIDList())

for tls_id in traci.trafficlight.getIDList():
    print("\nTraffic light:", tls_id)

    logics = traci.trafficlight.getAllProgramLogics(tls_id)

    for logic in logics:
        print("Program ID:", logic.programID)

        for index, phase in enumerate(logic.phases):
            print(
                "Phase:", index,
                "| Duration:", phase.duration,
                "| State:", phase.state
            )

traci.close()
print("\nTraffic light check completed.")
