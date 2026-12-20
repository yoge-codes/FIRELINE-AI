"""
FIRELINE - Synthetic Risk Prediction Engine
PS1: THE WIND SHIFT

Rule-based educational risk scoring.
Not a trained ML model or real-world forecast.
"""


class RiskPredictor:

    DIRECTIONS = {
        "North": (0, -1),
        "South": (0, 1),
        "East": (1, 0),
        "West": (-1, 0),
        "Northeast": (1, -1),
        "Northwest": (-1, -1),
        "Southeast": (1, 1),
        "Southwest": (-1, 1)
    }

    def __init__(self, grid_size=64):
        self.grid_size = grid_size

    def calculate_environmental_risk(
        self, temperature, humidity, wind_speed
    ):
        temperature = max(0, min(50, temperature))
        humidity = max(0, min(100, humidity))
        wind_speed = max(0, min(60, wind_speed))

        score = (
            temperature * 0.8
            + (100 - humidity) * 0.25
            + wind_speed * 0.5
        )

        return max(0, min(100, round(score, 2)))

    def get_category(self, score):
        if score >= 80:
            return "Critical"
        elif score >= 60:
            return "High"
        elif score >= 40:
            return "Moderate"
        return "Low"

    def calculate_cell_risk(
        self,
        fire_grid,
        x,
        y,
        environmental_risk,
        wind_direction=None
    ):
        burning_neighbours = 0
        downwind_neighbours = 0

        grid_size = len(fire_grid)
        wind_vector = self.DIRECTIONS.get(wind_direction)

        for dy in range(-1, 2):
            for dx in range(-1, 2):

                if dx == 0 and dy == 0:
                    continue

                nx = x + dx
                ny = y + dy

                if not (
                    0 <= nx < grid_size
                    and 0 <= ny < grid_size
                ):
                    continue

                if fire_grid[ny][nx] == 1:
                    burning_neighbours += 1

                    if wind_vector is not None:
                        movement_x = x - nx
                        movement_y = y - ny

                        alignment = (
                            movement_x * wind_vector[0]
                            + movement_y * wind_vector[1]
                        )

                        if alignment > 0:
                            downwind_neighbours += 1

        fire_influence = min(
            40,
            burning_neighbours * 8
            + downwind_neighbours * 4
        )

        current_state = fire_grid[y][x]

        if current_state == 1:
            fire_influence = 100
        elif current_state == 2:
            fire_influence = max(fire_influence, 50)

        score = (
            environmental_risk * 0.6
            + fire_influence * 0.4
        )

        score = round(max(0, min(100, score)), 2)

        return {
            "score": score,
            "category": self.get_category(score)
        }

    def generate_risk_grid(
        self,
        fire_grid,
        temperature,
        humidity,
        wind_speed,
        wind_direction=None
    ):
        environmental_risk = self.calculate_environmental_risk(
            temperature,
            humidity,
            wind_speed
        )

        if (
            wind_direction is not None
            and wind_direction not in self.DIRECTIONS
        ):
            raise ValueError(
                f"Invalid wind direction: {wind_direction}"
            )

        risk_grid = []

        for y in range(len(fire_grid)):
            row = []

            for x in range(len(fire_grid[y])):
                result = self.calculate_cell_risk(
                    fire_grid,
                    x,
                    y,
                    environmental_risk,
                    wind_direction
                )

                row.append(result["score"])

            risk_grid.append(row)

        return risk_grid

    def get_summary(self, risk_grid):
        counts = {
            "Low": 0,
            "Moderate": 0,
            "High": 0,
            "Critical": 0
        }

        scores = []

        for row in risk_grid:
            for score in row:
                scores.append(score)
                counts[self.get_category(score)] += 1

        total = len(scores)

        if total == 0:
            return {
                "average_risk": 0,
                "maximum_risk": 0,
                "minimum_risk": 0,
                "risk_categories": counts,
                "high_critical_cells": 0
            }

        return {
            "average_risk": round(sum(scores) / total, 2),
            "maximum_risk": max(scores),
            "minimum_risk": min(scores),
            "risk_categories": counts,
            "high_critical_cells": (
                counts["High"] + counts["Critical"]
            )
        }


if __name__ == "__main__":

    from ai_engine.fire_spread import FireSpreadSimulator

    simulator = FireSpreadSimulator()

    simulator.add_ignition((10, 10))
    simulator.add_ignition((45, 45))

    for _ in range(5):
        simulator.step()

    simulator.update_environment(
        wind_direction="South",
        wind_speed=35
    )

    predictor = RiskPredictor()

    risk_grid = predictor.generate_risk_grid(
        simulator.grid,
        temperature=simulator.temperature,
        humidity=simulator.humidity,
        wind_speed=simulator.wind_speed,
        wind_direction=simulator.wind_direction
    )

    print("\nFIRELINE - RISK PREDICTION TEST")
    print("=" * 40)
    print(predictor.get_summary(risk_grid))
