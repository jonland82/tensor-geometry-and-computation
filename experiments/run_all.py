"""Run all five experiments from any working directory."""
import gate_census
import network_schedules
import approximation
import propagation
import maxwell_walk

if __name__ == "__main__":
    gate_census.run()
    network_schedules.run()
    approximation.run()
    propagation.run()
    maxwell_walk.run()
    print("Finished. Plots are in experiments/plots; numerical results are in experiments/data.")
