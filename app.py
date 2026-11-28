from math import exp

from flask import Flask, request, render_template
from src.Airbnb.pipelines.Prediction_Pipeline import CustomData, PredictPipeline

app = Flask(__name__)

# Define the home route
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        try:
            def form_value(name):
                return request.form.get(name)

            room_type = form_value("room_type") or form_value("roomtype")
            room_type = {"Entire Home/Apt": "Entire home/apt", "Private Room": "Private room",
                         "Shared Room": "Shared room"}.get(room_type, room_type)
            city = form_value("city")
            city = {"Boston": "Boston", "Chicago": "Chicago", "Washington, D.C.": "DC",
                    "Los Angeles": "LA", "New York": "NYC", "San Francisco": "SF"}.get(city, city)
            cancellation_policy = (form_value("cancellation_policy") or form_value("canceltype")).lower()
            cancellation_policy = {"super strict": "super_strict_30",
                                   "advanced super strict": "super_strict_60"}.get(
                                       cancellation_policy, cancellation_policy)
            host_has_profile_pic = {"1": "t", "0": "f"}.get(
                form_value("host_has_profile_pic") or form_value("dp"))
            host_identity_verified = {"1": "t", "0": "f"}.get(
                form_value("host_identity_verified") or form_value("verify"))
            instant_bookable = {"1": "t", "0": "f"}.get(
                form_value("instant_bookable") or form_value("instbook"))

            # Validate and convert form data to CustomData object
            data = CustomData(
                property_type=form_value("property_type") or form_value("propertytype"),
                room_type=room_type,
                amenities=form_value("amenities") or form_value("amenties"),
                accommodates=form_value("accommodates"),
                bathrooms=form_value("bathrooms"),
                bed_type=form_value("bed_type") or form_value("bedtype"),
                cancellation_policy=cancellation_policy,
                cleaning_fee=form_value("cleaning_fee") or form_value("clean"),
                city=city,
                host_has_profile_pic=host_has_profile_pic,
                host_identity_verified=host_identity_verified,
                host_response_rate=form_value("host_response_rate") or form_value("hostresponse"),
                instant_bookable=instant_bookable,
                latitude=form_value("latitude") or form_value("lat"),
                longitude=form_value("longitude") or form_value("long"),
                number_of_reviews=form_value("number_of_reviews") or form_value("review"),
                review_scores_rating=form_value("review_scores_rating") or form_value("overallreview"),
                bedrooms=form_value("bedrooms"),
                beds=form_value("beds")
            )

            final_data = data.get_data_as_dataframe()

            # Make prediction
            predict_pipeline = PredictPipeline()
            pred = predict_pipeline.predict(final_data)
            result = f"${exp(float(pred[0])):.2f} per night"
            return render_template("index.html", result=result)

        except Exception as e:
            # Handle exceptions gracefully
            error_message = f"Error during prediction: {str(e)}"
            return render_template("error.html", error_message=error_message)

    else:
        # Render the initial page
        return render_template("index.html")

# Execution begins
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080, debug=True)
