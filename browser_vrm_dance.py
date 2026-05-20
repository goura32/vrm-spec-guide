"""
browser_vrm_dance.py

VRM model viewer with random gesticulation via browser.
Displays a VRM 3D avatar in the browser and makes it perform
random gestures (facial expressions, head movements, etc.)
every few seconds - like making it dance or express itself.
"""

import json
import random
import time
import webbrowser
import os
import urllib.request

# HTML template for Three.js + VRM rendering
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>VRM Random Gesticulation - Seed-san</title>
  <style>
    body {{ margin: 0; overflow: hidden; background: #1a1a2e;
      font-family: sans-serif; }}
    #canvas {{ width: 100vw; height: 100vh; }}
    #info {{ position: absolute; top: 10px; left: 10px; color: white;
      background: rgba(0,0,0,0.7); padding: 10px; border-radius: 5px; }}
    #status {{ position: absolute; bottom: 10px; left: 10px; color: #0f0;
      background: rgba(0,0,0,0.7); padding: 10px; border-radius: 5px; }}
    #instructions {{ position: absolute; top: 60px; left: 10px; color: white;
      background: rgba(0,0,0,0.7); padding: 10px; border-radius: 5px;
      font-size: 12px; }}
  </style>
  <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js">
  </script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/controls/
    OrbitControls.js">
  </script>
  <script src="https://cdn.jsdelivr.net/npm/three-vrm@3.0.0/lib/three-vrm.min.js">
  </script>
</head>
<body>
  <div id="info">VRM Random Gesticulation | Model: Seed-san</div>
  <div id="status">Status: Loading VRM...</div>
  <div id="instructions">
    <strong>Controls:</strong><br>
    Left click + drag: Rotate<br>
    Right click + drag: Pan<br>
    Scroll: Zoom
  </div>
  <canvas id="canvas"></canvas>
  <script>
    // Setup scene
    var scene = new THREE.Scene();
    scene.background = new THREE.Color(0xe0f0ff);

    var camera = new THREE.PerspectiveCamera(30,
       window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 1.4, 3);
    camera.lookAt(0, 1.0, 0);

    var renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('canvas'),
      antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);

    var controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.target.set(0, 1, 0);
    controls.rotateDelta.set(0, 0, 0);

    // Lights
    scene.add(new THREE.AmbientLight(0xffffff, 0.6));
    var dirLight = new THREE.DirectionalLight(0xffffff, 1);
    dirLight.position.set(5, 10, 7);
    dirLight.castShadow = true;
    scene.add(dirLight);
    scene.add(new THREE.HemisphereLight(0xffffff, 0x444444, 0.6));

    // Ground
    var groundGeo = new THREE.PlaneGeometry(10, 10);
    var ground = new THREE.Mesh(groundGeo,
      new THREE.MeshStandardMaterial({ color: 0xcccccc }));
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    // VRM loader
    var clock = new THREE.Clock();
    var vrm = null;
    var currentExpression = 'normal';

    var vrmUrl = '{vrm_url}';

    THREE.VRM.load(vrmUrl, function(loadedVrm) {{
      if (!loadedVrm) {{
        document.getElementById('status').textContent =
          'Status: Failed to load VRM';
        document.getElementById('status').style.color = '#f00';
        return;
      }}

      vrm = loadedVrm;
      vrm.rotation.y = Math.PI;
      scene.add(vrm);

      document.getElementById('status').textContent =
        'Status: Loaded | Expression: normal';
      document.getElementById('status').style.color = '#0f0';

      // Random gesture cycle
      function applyGesture() {{
        if (!vrm) {{
          vrm.update(clock.getDelta());
          requestAnimationFrame(applyGesture);
          return;
        }}

        var expressions = vrm.expressions;
        var lookAt = vrm.lookAt;
        var gestureType = Math.random();

        var exprName = 'normal';
        var weight = 0;

        if (gestureType < 0.15) {{
          exprName = 'happy';
          weight = Math.random() * 1.0;
        }} else if (gestureType < 0.25) {{
          exprName = 'angry';
          weight = Math.random() * 1.0;
        }} else if (gestureType < 0.35) {{
          exprName = 'sad';
          weight = Math.random() * 1.0;
        }} else if (gestureType < 0.45) {{
          exprName = 'joy';
          weight = Math.random() * 1.0;
        }} else if (gestureType < 0.55) {{
          exprName = 'surprised';
          weight = Math.random() * 1.0;
        }} else if (gestureType < 0.7) {{
          var lips = ['a','i','u','e','o'];
          exprName = lips[Math.floor(Math.random() * 5)];
          weight = Math.random() * 0.9;
        }} else if (gestureType < 0.85) {{
          exprName = 'blink';
          weight = Math.random() * 0.5;
        }} else {{
          exprName = 'normal';
          weight = 0;
        }}

        if (exprName !== currentExpression) {{
          expressions?.reset();
          currentExpression = exprName;
        }}
        if (expressions) {{
          expressions.setWeight(exprName, weight);
        }}

        // Random head rotation
        if (Math.random() < 0.3) {{
          lookAt.rotation.x = (Math.random() - 0.5) * 0.3;
          lookAt.rotation.y = (Math.random() - 0.5) * 0.5;
        }}

        var time = Math.floor(clock.getElapsedTime());
        document.getElementById('status').textContent =
          'Status: ' + exprName + ' (' + weight.toFixed(2) +
          ') | ' + time + 's';

        var delay = Math.random() * 2000 + 1500;
        setTimeout(applyGesture, delay);
      }}

      vrm.update(clock.getDelta());
      requestAnimationFrame(applyGesture);
    }});

    function animate() {{
      requestAnimationFrame(animate);
      if (vrm) {{
        vrm.update(clock.getDelta());
      }}
      controls.update();
      renderer.render(scene, camera);
    }}
    animate();

    window.addEventListener('resize', function() {{
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }});
  </script>
</body>
</html>
"""


def run():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    vrm_path = os.path.join(script_dir, 'models', 'Seed-san.vrm')

    # Show model info
    print("=" * 60)
    print("VRM Random Gesticulation Viewer")
    print("=" * 60)
    print("  VRM File: " + vrm_path)
    print("  Model Name: Seed-san")

    vrm_size = os.path.getsize(vrm_path)
    print("  File Size: %d bytes (%.1f MB)" % (vrm_size,
                                                      vrm_size / 1024 / 1024))
    print()

    # Write HTML file
    html_path = os.path.join(script_dir, 'browser_vrm_viewer.html')
    html = HTML_TEMPLATE.format(vrm_url="file://" + os.path.abspath(vrm_path))
    with open(html_path, "w") as f:
        f.write(html)

    print("HTML viewer created: " + html_path)
    print()

    # Open in browser
    web_url = "file://" + os.path.abspath(html_path)
    print("Opening: " + web_url)
    webbrowser.open(web_url)

    print()
    print("  Features:")
    print("   - Random facial expressions (happy, angry, sad, joy, surprised)")
    print("   - Lip-sync (mouth shapes: a, i, u, e, o)")
    print("   - Head rotation changes")
    print("   - Real-time physics simulation (SpringBone)")
    print("   - Orbit camera controls (mouse drag)")
    print()
    print("  Controls:")
    print("   - Left click + drag: Rotate view")
    print("   - Right click + drag: Pan view")
    print("   - Scroll: Zoom")
    print()
    print("  Expression cycle timing: 1.5s ~ 3.5s per gesture")
    print()
    print("  Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nVRM viewer stopped.")


if __name__ == "__main__":
    run()
