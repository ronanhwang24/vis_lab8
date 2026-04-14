import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from sklearn.cluster import KMeans

app = Flask(__name__)
datasets = ["blobs", "circles", "lines", "moons", "uniform"]

current_data = None
current_kmeans = None


@app.route("/")
def index():
    return render_template("index.html", datasets=datasets)

@app.route("/your_route", methods=["POST"])
def your_route_func():
    global current_data, current_kmeans

    request_data = request.get_json()
    action = request_data.get("action")

    # Run button
    if action == "run":
        dataset = request_data.get("dataset")
        n_clusters = request_data.get("n_clusters")
        user_centroids = request_data.get("centroids")

        # Load selected dataset
        df = pd.read_csv(f"static/datasets/{dataset}.csv")
        current_data = df

        # Use user-specified centroids, otherwise random
        if user_centroids:
            init = np.array([[c["x"], c["y"]] for c in user_centroids])
        else:
            init = "random"

        # Create model
        current_kmeans = KMeans(
            n_clusters=n_clusters,
            init=init,
            n_init=1,
            max_iter=1
        )

        # Perform first iteration
        labels = current_kmeans.fit_predict(df[['x', 'y']])

    # Step button
    elif action == "step":
        if current_kmeans is None:
            return {"error": "Run KMeans first!"}
        
        user_centroids = request_data.get("centroids")
        if user_centroids:
            init = np.array([[c["x"], c["y"]] for c in user_centroids])

            current_kmeans = KMeans(
                n_clusters=current_kmeans.n_clusters,
                init=init,
                n_init=1,
                max_iter=1
            )

        labels = current_kmeans.fit_predict(current_data[['x', 'y']])

    # Visualization
    points = []
    for i, row in current_data.iterrows():
        points.append({
            "x": row["x"],
            "y": row["y"],
            "color": int(labels[i])
        })

    centroids = []
    for c in current_kmeans.cluster_centers_:
        centroids.append({"x": c[0], "y": c[1]})

    return {
        "points": points,
        "centroids": centroids
    }


if __name__ == "__main__":
    app.run(debug=True)
