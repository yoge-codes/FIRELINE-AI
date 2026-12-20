"""
FIRELINE - Simulation Manager
PS1: THE WIND SHIFT

Synthetic educational simulation only.
"""

from ai_engine.fire_spread import FireSpreadSimulator
from ai_engine.risk_prediction import RiskPredictor

from backend.event_generator import generate_wind_shift_scenario

from agents.firefighting_units import FirefightingUnit
from agents.unit_failure_manager import (
    mark_unit_failed,
    get_available_units
)
from agents.resource_optimisation import allocate_resources


class SimulationManager:

    DIRECTION_MAP = {
        "North": "North",
        "South": "South",
        "East": "East",
        "West": "West",
        "North-East": "Northeast",
        "North-West": "Northwest",
        "South-East": "Southeast",
        "South-West": "Southwest",
        "Northeast": "Northeast",
        "Northwest": "Northwest",
        "Southeast": "Southeast",
        "Southwest": "Southwest"
    }

    def __init__(
        self,
        grid_size=64,
        temperature=32,
        humidity=45,
        wind_speed=15,
        wind_direction="North"
    ):

        normalized_direction = self.DIRECTION_MAP.get(wind_direction)

        if normalized_direction is None:
            raise ValueError(
                f"Unsupported wind direction: {wind_direction}"
            )

        self.temperature = max(10, min(50, temperature))
        self.humidity = max(0, min(100, humidity))

        self.simulator = FireSpreadSimulator(grid_size=grid_size)
        self.predictor = RiskPredictor(grid_size=grid_size)

        self.simulator.update_environment(
            temperature=self.temperature,
            humidity=self.humidity,
            wind_speed=max(0, min(60, wind_speed)),
            wind_direction=normalized_direction
        )

        self.units = [
            FirefightingUnit("F001", (2, 3), 1000),
            FirefightingUnit("F002", (5, 6), 1500),
            FirefightingUnit("F003", (8, 2), 800)
        ]

        self.events = generate_wind_shift_scenario(
            current_direction=normalized_direction,
            current_speed=self.simulator.wind_speed
        )

        self.event_history = []
        self.results_history = []
        self.allocations = []

        self.simulator.add_ignition((10, 10))
        self.simulator.add_ignition((45, 45))

    def process_events(self, current_step):

        for scheduled in self.events:

            if scheduled["step"] != current_step:
                continue

            event = scheduled["event"].copy()
            event["step"] = current_step
            event_type = event["event_type"]

            if event_type == "WIND_SHIFT":

                self.simulator.update_environment(
                    wind_direction=event["new_direction"],
                    wind_speed=event["new_speed"]
                )

            elif event_type == "UNIT_FAILURE":

                result = mark_unit_failed(
                    self.units,
                    event["unit_id"]
                )

                event["result"] = result
                self.reallocate_resources()

            elif event_type == "SECONDARY_IGNITION":

                self.simulator.add_ignition(event["location"])

            event["status"] = "COMPLETED"
            self.event_history.append(event)

            print(f"\nEVENT: {event_type}")
            print(event)

    def reallocate_resources(self):

        risk_grid = self.predictor.generate_risk_grid(
            self.simulator.grid,
            self.temperature,
            self.humidity,
            self.simulator.wind_speed,
        wind_direction=self.simulator.wind_direction
        )

        zones = []

        for risk_name in ["Critical", "High", "Moderate"]:

            candidates = []

            for y, row in enumerate(risk_grid):
                for x, score in enumerate(row):

                    if self.predictor.get_category(score) == risk_name:
                        candidates.append((score, x, y))

            if candidates:

                score, x, y = max(candidates)

                zones.append({
                    "name": f"{risk_name} Zone",
                    "risk": risk_name,
                    "location": (x, y)
                })

        for unit in self.units:
            if unit.status == "Assigned":
                unit.release_unit()

        self.allocations = allocate_resources(
            self.units,
            zones
        )

        return self.allocations

    def run_step(self):

        next_step = self.simulator.simulation_step + 1

        self.process_events(next_step)

        stats = self.simulator.step()

        risk_grid = self.predictor.generate_risk_grid(
            self.simulator.grid,
            self.temperature,
            self.humidity,
            self.simulator.wind_speed,
        wind_direction=self.simulator.wind_direction
        )

        risk_summary = self.predictor.get_summary(risk_grid)

        result = {
            "step": stats["step"],
            "fire": stats,
            "risk": risk_summary,
            "temperature": self.simulator.temperature,
            "humidity": self.simulator.humidity,
            "wind_direction": self.simulator.wind_direction,
            "wind_speed": self.simulator.wind_speed,
            "available_units": len(get_available_units(self.units)),
            "failed_units": [
                unit.unit_id
                for unit in self.units
                if unit.status == "Failed"
            ]
        }

        self.results_history.append(result)

        return result

    def run_simulation(self, total_steps=15):

        print("\nFIRELINE - PS1 COMPLETE SIMULATION")
        print("=" * 55)

        print(
            "Initial environment:",
            self.temperature,
            "°C |",
            self.humidity,
            "% humidity |",
            self.simulator.wind_direction,
            self.simulator.wind_speed,
            "km/h"
        )

        for _ in range(total_steps):

            result = self.run_step()

            print(
                f"\nSTEP {result['step']} | "
                f"Burning: {result['fire']['burning_cells']} | "
                f"Burned: {result['fire']['burned_cells']} | "
                f"Risk: {result['risk']['average_risk']} | "
                f"Wind: {result['wind_direction']} "
                f"{result['wind_speed']} km/h"
            )

        print("\nSIMULATION COMPLETED")
        print("Total events:", len(self.event_history))
        print("Final fire statistics:", self.simulator.get_stats())
        print("Final allocations:", self.allocations)

        return self.results_history


if __name__ == "__main__":

    manager = SimulationManager()
    manager.run_simulation(total_steps=15)
