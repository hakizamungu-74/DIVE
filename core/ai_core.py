
"""
DIVE - Central AI Core
Version 0.1.0

Coordinates the different DIVE components.
"""


class DIVECore:

    def __init__(self):
        self.name = "DIVE"
        self.version = "0.1.0"

        self.components = {
            "carbon": "carbon.calculator",
            "satellite": "satellite.analyzer",
            "satellite_nyungwe": "satellite.analyze_sentinel",
            "voice": "voice.assistant",
            "intelligence": "intelligence.gemini_engine"
        }

    def get_status(self):
        return {
            "system": self.name,
            "version": self.version,
            "components": self.components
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
