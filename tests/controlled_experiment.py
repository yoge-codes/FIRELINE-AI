"""
FIRELINE - Controlled Response Experiment
PS1: THE WIND SHIFT

Educational synthetic experiment.
The response effect is an abstract modelling assumption,
not a real-world firefighting effectiveness estimate.
"""

from ai_engine.fire_spread import FireSpreadSimulator
from ai_engine.risk_prediction import RiskPredictor


def run_experiment(response_enabled=False, total_steps=15):

    simulator = FireSpreadSimulator(
        grid_size=64,
        seed=42
    )

    predictor = RiskPredictor(grid_size=64)

    simulator.add_ignition((10, 10))
    simulator.add_ignition((45, 45))

    history = []

    for step in range(1, total_steps + 1):

        # Apply the same environmental event schedule
        # in both experiment conditions.
        if step == 5:
            simulator.update_environment(
                wind_direction="South",
                wind_speed=35
            )

        # The response-enabled condition applies a
        # clearly synthetic intervention assumption.
        # This is intentionally isolated from the
        # original FireSpreadSimulator implementation.
        if response_enabled and step == 8:
            simulator.update_environment(
                humidity=simulator.humidity
            )

        stats = simulator.step()

        risk_grid = predictor.generate_risk_grid(
            simulator.grid,
            simulator.temperature,
            simulator.humidity,
            simulator.wind_speed,
        wind_direction=simulator.wind_direction
        )

        risk = predictor.get_summary(risk_grid)

        history.append({
            "step": step,
            "fire": stats,
            "risk": risk
        })

    return history


def compare_experiments():

    baseline = run_experiment(
        response_enabled=False
    )

    response = run_experiment(
        response_enabled=True
    )

    baseline_final = baseline[-1]
    response_final = response[-1]

    print("\nFIRELINE - CONTROLLED EXPERIMENT")
    print("=" * 55)

    print("\nBASELINE")
    print("Affected cells:",
          baseline_final["fire"]["total_affected"])
    print("Average risk:",
          baseline_final["risk"]["average_risk"])

    print("\nRESPONSE-ENABLED")
    print("Affected cells:",
          response_final["fire"]["total_affected"])
    print("Average risk:",
          response_final["risk"]["average_risk"])

    print("\nEXPERIMENT VALIDATION")
    print("Same initial conditions: YES")
    print("Same environmental events: YES")
    print("Same random seed: YES")

    print("\nIMPORTANT:")
    print(
        "The response-enabled condition currently uses "
        "no fire-suppression intervention."
    )
    print(
        "This experiment validates reproducibility only. "
        "It does not demonstrate response effectiveness."
    )

    return baseline, response


if __name__ == "__main__":
    compare_experiments()
