
"""
DIVE - Central AI Core
Version 0.1.0

Coordinates the different DIVE components.
"""

import sqlite3


class DIVECore:

    def __init__(self):
        self.name = "DIVE"
        self.version = "0.1.0"

        self.components = {
            "carbon": "carbon.calculator",
            "satellite": "satellite.analyzer",
            "satellite_nyungwe": "satellite.analyze_sentinel",
            "voice": "voice.assistant",
            "intelligence": "intelligence.gemini_engine",
            "carbon_market": "carbon_market.store",
            "carbon_projects": "carbon_projects.store",
            "biodiversity": "biodiversity.store",
            "forest": "forest.analyzer",
            "environmental_risk": "environmental_risk.assessor",
            "conservation": "conservation.store"
        }

    def get_status(self):
        return {
            "system": self.name,
            "version": self.version,
            "components": self.components
        }

    def _process_module_request(
        self,
        component,
        data,
        handlers
    ):
        action = data.get("action")
        parameters = data.get("parameters", {})

        if not isinstance(action, str) or not action:
            return {
                "success": False,
                "component": component,
                "error_code": "invalid_input",
                "error": "An action is required."
            }

        if action not in handlers:
            return {
                "success": False,
                "component": component,
                "error_code": "invalid_input",
                "error": f"Unknown action for {component}: {action}"
            }

        if not isinstance(parameters, dict):
            return {
                "success": False,
                "component": component,
                "error_code": "invalid_input",
                "error": "Module parameters must be a dictionary."
            }

        try:
            result = handlers[action](**parameters)

            return {
                "success": True,
                "component": component,
                "result": result
            }

        except LookupError as error:
            return {
                "success": False,
                "component": component,
                "error_code": "not_found",
                "error": str(error)
            }

        except (ValueError, TypeError, KeyError) as error:
            return {
                "success": False,
                "component": component,
                "error_code": "invalid_input",
                "error": str(error)
            }

        except sqlite3.Error as error:
            return {
                "success": False,
                "component": component,
                "error_code": "storage_error",
                "error": str(error)
            }

    def process_request(self, component, data):

        if not isinstance(data, dict):
            return {
                "success": False,
                "error": "Request data must be a dictionary."
            }

        if component == "carbon":

            from carbon.calculator import calculate_carbon

            biomass = data.get("biomass")

            if biomass is None:
                return {
                    "success": False,
                    "error": "Biomass value is required."
                }

            try:
                result = calculate_carbon(biomass)

                return {
                    "success": True,
                    "component": "carbon",
                    "result": result
                }

            except (ValueError, TypeError) as error:
                return {
                    "success": False,
                    "error": str(error)
                }

        if component == "satellite":

            from satellite.analyzer import calculate_ndvi

            nir = data.get("nir")
            red = data.get("red")

            if nir is None or red is None:
                return {
                    "success": False,
                    "error": "Both NIR and red data are required."
                }

            try:
                ndvi = calculate_ndvi(nir, red)

                return {
                    "success": True,
                    "component": "satellite",
                    "ndvi": ndvi.tolist(),
                    "mean_ndvi": float(ndvi.mean())
                }

            except (ValueError, TypeError) as error:
                return {
                    "success": False,
                    "error": str(error)
                }

        if component == "satellite_nyungwe":

            from satellite.analyze_sentinel import analyze_nyungwe

            try:
                result = analyze_nyungwe()

                return {
                    "success": True,
                    "component": "satellite_nyungwe",
                    "result": result
                }

            except Exception as error:
                return {
                    "success": False,
                    "component": "satellite_nyungwe",
                    "error": str(error)
                }

        if component == "explain_carbon":

            from intelligence.explainer import explain_carbon

            result = data.get("result")

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "error": "A valid carbon result is required."
                }

            try:
                explanation = explain_carbon(result)

                return {
                    "success": True,
                    "component": "intelligence",
                    "explanation": explanation
                }

            except (KeyError, TypeError, ValueError) as error:
                return {
                    "success": False,
                    "error": str(error)
                }

        if component == "explain_satellite":

            from intelligence.explainer import explain_ndvi

            mean_ndvi = data.get("mean_ndvi")

            if mean_ndvi is None:
                return {
                    "success": False,
                    "error": "Mean NDVI is required."
                }

            try:
                explanation = explain_ndvi(mean_ndvi)

                return {
                    "success": True,
                    "component": "intelligence",
                    "explanation": explanation
                }

            except (TypeError, ValueError) as error:
                return {
                    "success": False,
                    "error": str(error)
                }

        if component == "carbon_market":

            from carbon_market.store import (
                create_market_reference,
                estimate_valuation,
                list_market_references
            )

            return self._process_module_request(
                component,
                data,
                {
                    "create_reference": create_market_reference,
                    "list_references": list_market_references,
                    "estimate_valuation": estimate_valuation
                }
            )

        if component == "carbon_projects":

            from carbon_projects.store import (
                advance_carbon_project_stage,
                create_carbon_project,
                get_carbon_project,
                get_project_history,
                record_project_update
            )

            return self._process_module_request(
                component,
                data,
                {
                    "create": create_carbon_project,
                    "get": get_carbon_project,
                    "advance_stage": advance_carbon_project_stage,
                    "record_update": record_project_update,
                    "history": get_project_history
                }
            )

        if component == "biodiversity":

            from biodiversity.store import (
                create_observation,
                create_species,
                get_observation,
                list_species,
                search_observations
            )

            return self._process_module_request(
                component,
                data,
                {
                    "create_species": create_species,
                    "list_species": list_species,
                    "create_observation": create_observation,
                    "get_observation": get_observation,
                    "search_observations": search_observations
                }
            )

        if component == "forest":

            from forest.analyzer import analyze_ndvi_datasets

            return self._process_module_request(
                component,
                data,
                {
                    "analyze": analyze_ndvi_datasets
                }
            )

        if component == "environmental_risk":

            from environmental_risk.assessor import (
                assess_environmental_risk
            )

            return self._process_module_request(
                component,
                data,
                {
                    "assess": assess_environmental_risk
                }
            )

        if component == "conservation":

            from conservation.store import (
                add_conservation_task,
                complete_conservation_task,
                create_conservation_project,
                generate_conservation_report,
                get_conservation_project,
                get_conservation_summary,
                record_conservation_progress
            )

            return self._process_module_request(
                component,
                data,
                {
                    "create": create_conservation_project,
                    "get": get_conservation_project,
                    "add_task": add_conservation_task,
                    "complete_task": complete_conservation_task,
                    "record_progress": record_conservation_progress,
                    "summary": get_conservation_summary,
                    "report": generate_conservation_report
                }
            )

        if component not in self.components:
            return {
                "success": False,
                "error": f"Unknown component: {component}"
            }

        return {
            "success": False,
            "component": component,
            "message": "This component is not connected yet."
        }


if __name__ == "__main__":

    dive = DIVECore()

    print("========== DIVE AI CORE ==========")
    print(dive.get_status())

    result = dive.process_request(
        "satellite",
        {
            "nir": [[0.80, 0.70], [0.20, 0.10]],
            "red": [[0.10, 0.20], [0.30, 0.20]]
        }
    )

    print("\nSATELLITE TEST")
    print(result)
