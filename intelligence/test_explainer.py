from intelligence.explainer import explain_carbon, explain_ndvi
from carbon.calculator import calculate_carbon

carbon_result = calculate_carbon(100)

print("========== CARBON EXPLANATION ==========")
print(explain_carbon(carbon_result))

print("\n========== SATELLITE EXPLANATION ==========")
print(explain_ndvi(0.20))