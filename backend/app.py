from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Campus floor names
floor_names = [
    "Ground Floor",
    "First Floor",
    "Second Floor",
    "Third Floor",
    "Fourth Floor",
    "Fifth Floor"
]

# Initial campus energy data
campus_buildings = [
    {
        "id": 1,
        "name": "Admin Block",
        "floors": [120, 150, 135, 110, 95, 100]
    },
    {
        "id": 2,
        "name": "Civil Department",
        "floors": [100, 125, 115, 105, 90, 95]
    },
    {
        "id": 3,
        "name": "AIML Department",
        "floors": [115, 140, 130, 120, 100, 110]
    },
    {
        "id": 4,
        "name": "CSE Department",
        "floors": [130, 160, 145, 135, 120, 125]
    },
    {
        "id": 5,
        "name": "Mechanical Department",
        "floors": [125, 145, 130, 115, 105, 110]
    },
    {
        "id": 6,
        "name": "Data Science Department",
        "floors": [110, 135, 125, 115, 100, 105]
    }
]

# Create floor records
for building in campus_buildings:
    building["floor_records"] = []

    for index, energy in enumerate(building["floors"]):
        building["floor_records"].append({
            "floor_name": floor_names[index],
            "energy_consumption": energy,
            "recorded_at": datetime.now().isoformat()
        })


# Home route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Smart Campus Energy Backend is running!"
    })


# Get all buildings
@app.route("/api/buildings", methods=["GET"])
def get_buildings():

    buildings = []

    for building in campus_buildings:

        total_energy = sum(
            floor["energy_consumption"]
            for floor in building["floor_records"]
        )

        buildings.append({
            "id": building["id"],
            "name": building["name"],
            "total_energy": total_energy
        })

    return jsonify(buildings)


# Get total campus energy
@app.route("/api/campus/total", methods=["GET"])
def get_campus_total():

    total = 0

    for building in campus_buildings:
        total += sum(
            floor["energy_consumption"]
            for floor in building["floor_records"]
        )

    return jsonify({
        "total_energy": total
    })


# Get floor-wise energy
@app.route(
    "/api/buildings/<int:building_id>/floors",
    methods=["GET"]
)
def get_floor_energy(building_id):

    building = next(
        (
            item for item in campus_buildings
            if item["id"] == building_id
        ),
        None
    )

    if building is None:
        return jsonify({"error": "Building not found"}), 404

    return jsonify(building["floor_records"])


# Update floor energy
@app.route(
    "/api/buildings/<int:building_id>/floors/<path:floor_name>",
    methods=["PUT"]
)
def update_floor_energy(building_id, floor_name):

    building = next(
        (
            item for item in campus_buildings
            if item["id"] == building_id
        ),
        None
    )

    if building is None:
        return jsonify({"error": "Building not found"}), 404

    data = request.get_json(silent=True)

    if not data or "energy_consumption" not in data:
        return jsonify({
            "error": "Energy consumption is required"
        }), 400

    try:
        energy = float(data["energy_consumption"])

        if energy < 0 or energy != energy or energy == float("inf"):
            raise ValueError()

    except (ValueError, TypeError):
        return jsonify({
            "error": "Enter a valid non-negative energy value"
        }), 400

    floor = next(
        (
            item for item in building["floor_records"]
            if item["floor_name"] == floor_name
        ),
        None
    )

    if floor is None:
        return jsonify({"error": "Floor not found"}), 404

    floor["energy_consumption"] = energy
    floor["recorded_at"] = datetime.now().isoformat()

    return jsonify({
        "message": "Energy updated successfully",
        "building": building["name"],
        "floor": floor_name,
        "energy_consumption": energy
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )