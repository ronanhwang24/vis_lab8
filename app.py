import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from sklearn.cluster import KMeans

app = Flask(__name__)
datasets = ["blobs", "circles", "lines", "moons", "uniform"]

current_data = None
current_kmeans = None
history = []
curr_step = 0


@app.route("/")
def index():
    return render_template("index.html", datasets=datasets)

@app.route("/your_route", methods=["POST"])
def your_route_func():
    global current_data, current_kmeans, history, curr_step

    request_data = request.get_json()
    action = request_data.get("action")
    dataset = request_data.get("dataset")
    n_clusters = request_data.get("n_clusters")
    user_centroids = request_data.get("centroids")

    # Load selected dataset
    df = pd.read_csv(f"static/datasets/{dataset}.csv")
    current_data = df

    # Run button
    if action == "run":

        # history = []
        # curr_step = 0

        # Use user-specified centroids, otherwise random
        if history and curr_step < len(history):
            init = np.array([[c["x"], c["y"]] for c in history[curr_step]["centroids"]])
        elif user_centroids:
            init = np.array([[c["x"], c["y"]] for c in user_centroids])
        else:
            init = np.random.uniform(df[['x', 'y']].values.min(axis = 0),
                                        df[['x', 'y']].values.max(axis = 0),
                                        size = (n_clusters, 2))
        converged = False

        while not converged: 
            prev_centroids = init.copy()
            # Create model
            current_kmeans = KMeans(
                n_clusters=n_clusters,
                init=init,
                n_init=1,
                max_iter=1
            )

            # Perform first iteration
            labels = current_kmeans.fit_predict(df[['x', 'y']])
            new_centroids = current_kmeans.cluster_centers_

            history.append({"centroids": [{"x": c[0], "y": c[1]} for c in new_centroids], 
                            "labels": labels.tolist(),
                            "points": [{"x": row["x"], "y": row["y"], "color": int(labels[i])}
                                       for i, row in df.iterrows()]})

            if (np.allclose(prev_centroids, new_centroids)):
                converged = True

            init = new_centroids

        curr_step = len(history) - 1

    # Step button
    elif action == "step":
        if curr_step < len(history) - 1:
            history = history[:curr_step + 1]

        if history:
            init = np.array([[c["x"], c["y"]] for c in history[curr_step]["centroids"]])
        elif user_centroids:
            init = np.array([[c["x"], c["y"]] for c in user_centroids])
        else:
            init = np.random.uniform(current_data[['x', 'y']].values.min(axis = 0),
                                    current_data[['x', 'y']].values.max(axis = 0),
                                    size = (n_clusters, 2))

        current_kmeans = KMeans(
            n_clusters=len(init),
            init=init,
            n_init=1,
            max_iter=1
        )

        labels = current_kmeans.fit_predict(current_data[['x', 'y']])
        new_centroids = current_kmeans.cluster_centers_

        history.append({"centroids": [{"x": c[0], "y": c[1]} for c in new_centroids], 
                        "labels": labels.tolist(),
                        "points": [{"x": row["x"], "y": row["y"], "color": int(labels[i])}
                                       for i, row in current_data.iterrows()]})
        curr_step = len(history) - 1

    # Back button
    elif action == "back":
        if not history: 
            return {"error": "no history"}
        
        curr_step = max(0, curr_step - 1)

    elif action == "reset":
        history = []
        curr_step = 0
        current_kmeans = None

    # Visualization
    if not history or curr_step >= len(history):
        return {"error": "invalid state"}
    
    state = history[curr_step]
    labels = state["labels"]
    centroids = state["centroids"]

    points = []
    for i, row in current_data.iterrows():
        points.append({
            "x": row["x"],
            "y": row["y"],
            "color": int(labels[i])
        })

    # centroids = []
    # for c in centroids_list:
    #     centroids.append({"x": c[0], "y": c[1]})

    return {
        "points": points,
        "centroids": centroids,
        "step": curr_step,
        "history": history
    }


if __name__ == "__main__":
    app.run(debug=True)
