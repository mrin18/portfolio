// ============================================================
// VIEWER.JS: draws the 3D models and builds the project screens.
//
// What it does:
//  1. Creates one 3D viewer per project.
//  2. Makes the models spin and explode/grow on hover (or tap on phones).
//  3. Builds the full-screen project pages from js/projects.js.
// You normally don't need to edit this file.
// ============================================================

const views = [];   // keeps track of every 3D viewer on the page
const MODEL_INTERACTION_RADIUS = 180;
const MIN_MODEL_ZOOM = .6;
const MAX_MODEL_ZOOM = 2.5;

function isWithinModelRadius(el, event) {
  const bounds = el.getBoundingClientRect();
  const dx = event.clientX - (bounds.left + bounds.width / 2);
  const dy = event.clientY - (bounds.top + bounds.height / 2);
  return dx * dx + dy * dy <= MODEL_INTERACTION_RADIUS * MODEL_INTERACTION_RADIUS;
}

// Creates one 3D viewer inside the element el, showing project p
function makeView(el, p) {
  let renderer = null;
  let pixelRatio = Math.min(devicePixelRatio, matchMedia('(max-width: 760px)').matches ? 1.5 : 2);
  let unavailableMessage = null;

  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(35, 1, .1, 60);
  cam.position.set(0, .4, 11);
  cam.lookAt(0, 0, 0);

  // Lights
  scene.add(new THREE.AmbientLight(0xffffff, .75));
  const sun = new THREE.DirectionalLight(0xffffff, .9);
  sun.position.set(4, 6, 5);
  scene.add(sun);

  // The model sits inside "model", which sits inside "holder" (for spinning and sizing)
  const model = new THREE.Group();
  const holder = new THREE.Group();
  if (p.model) {
    new THREE.GLTFLoader().load(p.model,
      gltf => {
        const importedModel = new THREE.Group();
        importedModel.add(gltf.scene);
        importedModel.updateMatrixWorld(true);

        const bounds = new THREE.Box3().setFromObject(importedModel);
        const size = bounds.getSize(new THREE.Vector3());
        const center = bounds.getCenter(new THREE.Vector3());
        const largestDimension = Math.max(size.x, size.y, size.z);
        if (!Number.isFinite(largestDimension) || largestDimension <= 0) {
          console.error(`Model "${p.model}" has no visible geometry.`);
          return;
        }

        const fitScale = 2.5 / largestDimension;
        importedModel.scale.setScalar(fitScale);
        importedModel.position.copy(center).multiplyScalar(-fitScale);
        model.add(importedModel);
        model.updateMatrixWorld(true);

        const meshes = [];
        let componentContainer = null;
        const containsMesh = object => object.isMesh || object.children.some(containsMesh);
        importedModel.traverse(object => {
          if (object.isMesh) meshes.push(object);
          if (!componentContainer && object.children.filter(containsMesh).length > 1) {
            componentContainer = object;
          }
        });

        const isA40 = p.id === 'a40' || (p.model || '').includes('/A40_GLB/');
        let components = [];
        if (p.kind === 'assembly' && isA40) {
          importedModel.traverse(object => {
            if (/^\d+_/.test(object.name) && containsMesh(object)) {
              components.push(object);
            }
          });
        } else if (p.kind === 'assembly' && componentContainer) {
          components = componentContainer.children.filter(containsMesh);
        }

        if (p.kind === 'assembly' && components.length) {
          const assemblyCenter = new THREE.Box3()
            .setFromObject(importedModel)
            .getCenter(new THREE.Vector3());
          components.forEach((component, index) => {
            component.userData.home = component.position.clone();
            component.userData.ex = new THREE.Vector3();

            const partBounds = new THREE.Box3().setFromObject(component);
            const partCenter = partBounds.getCenter(new THREE.Vector3());
            let direction = new THREE.Vector3();
            let explodeDistance = .45;

            if (isA40) {
              const componentName = component.name.toLowerCase();
              const isSidewaysKeyless = (
                componentName.includes('setting_stem')
                || componentName.includes('clutch_collar')
                || componentName.includes('stem_collar')
                || componentName.includes('stem_bushing')
                || componentName.includes('selector_pivot')
                || componentName.includes('setting_yoke')
                || componentName.includes('pull_lever')
                || componentName.includes('detent_leaf')
                || componentName.includes('leaf_anchor')
                || componentName.includes('crown')
                || componentName.includes('stem_gasket')
              );

              if (isSidewaysKeyless) {
                direction.set(1, 0, 0);
                explodeDistance = componentName.includes('crown') ? 1.35 : .95;
              } else {
                const depthOffset = partCenter.z - assemblyCenter.z;
                const side = depthOffset >= 0 ? 1 : -1;
                direction.set(0, 0, side);

                const stagger = components.length > 1
                  ? index / (components.length - 1)
                  : .5;
                explodeDistance = .5 + stagger * 1.4;
              }
            } else {
              let radialDirection = partCenter.clone().sub(assemblyCenter);
              if (radialDirection.lengthSq() < 1e-8) {
                const y = 1 - (2 * (index + .5)) / components.length;
                const radius = Math.sqrt(Math.max(0, 1 - y * y));
                const angle = index * 2.399963;
                radialDirection.set(Math.cos(angle) * radius, y, Math.sin(angle) * radius);
              }
              direction.copy(radialDirection.normalize());
              explodeDistance =
              component.name.toLowerCase().includes('faceplate') ? .95
                : component.name.toLowerCase().includes('nozzletop') ? .8
                : component.name.toLowerCase().includes('nozzle') ? .3
                : .45;
            }
            const localCenter = component.parent.worldToLocal(partCenter.clone());
            const localTarget = component.parent.worldToLocal(
              partCenter.clone().addScaledVector(direction, explodeDistance)
            );
            component.userData.ex.copy(localTarget.sub(localCenter));
          });
        } else {
          if (p.kind === 'assembly') {
            console.error(`Model "${p.model}" does not contain separate assembly components.`);
          }
          meshes.forEach(mesh => {
            mesh.userData.home = mesh.position.clone();
            mesh.userData.ex = new THREE.Vector3();
          });
        }
      },
      undefined,
      error => console.error(`Could not load model "${p.model}":`, error)
    );
  } else {
    console.error(`Project "${p.name}" does not have a GLB model path.`);
  }
  const isA40Project = p.id === 'a40' || (p.model || '').includes('/A40_GLB/');
  model.rotation.x = isA40Project ? 0 : .3;
  holder.add(model);
  holder.rotation.y = isA40Project ? 0 : .6;
  scene.add(holder);

  const v = {
    renderer, scene, cam, p, model, holder,
    t: 0,             // how far the parts have moved apart (0 = together, 1 = apart)
    target: 0,
    sc: 1.25,         // current size
    scT: 1.25,        // target size
    zoom: 1,
    spin: false,
    orbiting: false,
    lightboxMode: false,
    pointerX: 0,
    pointerY: 0,
    vis: false,       // is this screen on the screen right now?
    on: false
  };

  // Keep the drawing the right size when the window changes
  const fit = () => {
    if (!renderer) return;
    const w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;
    const nextPixelRatio = Math.min(devicePixelRatio, matchMedia('(max-width: 760px)').matches ? 1.5 : 2);
    if (nextPixelRatio !== pixelRatio) {
      pixelRatio = nextPixelRatio;
      renderer.setPixelRatio(pixelRatio);
    }
    renderer.setSize(w, h, false);
    cam.aspect = w / h;
    cam.updateProjectionMatrix();
  };
  const createRenderer = () => {
    if (renderer) return;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch (error) {
      console.error(`Could not create a WebGL viewer for "${p.name}":`, error);
      if (!unavailableMessage) {
        unavailableMessage = document.createElement('p');
        unavailableMessage.className = 'viewer-unavailable';
        unavailableMessage.textContent = '3D preview is temporarily unavailable.';
        el.appendChild(unavailableMessage);
      }
      return;
    }

    unavailableMessage?.remove();
    unavailableMessage = null;
    v.renderer = renderer;
    renderer.setPixelRatio(pixelRatio);
    el.appendChild(renderer.domElement);
    fit();
  };
  const releaseRenderer = () => {
    if (!renderer) return;
    const releasedRenderer = renderer;
    renderer = null;
    v.renderer = null;
    releasedRenderer.forceContextLoss();
    releasedRenderer.dispose();
    releasedRenderer.domElement.remove();
  };
  const resizeObserver = new ResizeObserver(fit);
  resizeObserver.observe(el);

  // Only animate viewers that are actually visible (saves battery)
  const visibilityObserver = new IntersectionObserver(
    e => {
      v.vis = e[0].intersectionRatio > .2;
      if (v.vis) createRenderer();
      else releaseRenderer();
    },
    { threshold: [0, .2, .6] }
  );
  visibilityObserver.observe(el);

  views.push(v);
  v.dispose = () => {
    resizeObserver.disconnect();
    visibilityObserver.disconnect();
    releaseRenderer();
    unavailableMessage?.remove();
    const index = views.indexOf(v);
    if (index !== -1) views.splice(index, 1);
  };
  return v;
}

// Called on hover (or tap). Assemblies pull apart and grow slightly;
// single parts grow. Both start spinning.
function setOn(v, on) {
  v.on = on;
  v.spin = on;
  if (v.p.kind === 'assembly') {
    v.target = on ? 1 : 0;
    v.scT = on ? 1.35 : 1.25;
  } else {
    v.scT = on ? 1.7 : 1.25;
  }
}

function setViewerLightboxMode(v, enabled) {
  v.lightboxMode = enabled;
  v.on = false;
  v.spin = false;
  v.t = 0;
  v.target = 0;
  v.sc = 1.25;
  v.scT = 1.25;
  v.zoom = 1;
}

function zoomViewer(v, deltaY) {
  const zoomFactor = Math.exp(-deltaY * .001);
  v.zoom = Math.max(MIN_MODEL_ZOOM, Math.min(MAX_MODEL_ZOOM, v.zoom * zoomFactor));
}

function toggleAssemblyExplode(v) {
  if (v.p.kind !== 'assembly') return;
  v.spin = false;
  v.on = false;
  v.target = v.target > .5 ? 0 : 1;
}

function attachModelInteraction(stage, v, activeElement = stage, onActivate, enableOrbit = false, activateAnywhere = false) {
  let orbitMoved = false;
  let suppressClickUntil = 0;

  if (enableOrbit) {
    stage.classList.add('orbit-enabled');
    stage.addEventListener('pointerdown', e => {
      if (e.target instanceof Element && e.target.closest('button')) return;
      if ((e.pointerType === 'mouse' && e.button !== 0)
        || (e.pointerType !== 'mouse' && e.pointerType !== 'touch' && e.pointerType !== 'pen')) return;
      v.orbiting = true;
      orbitMoved = false;
      v.pointerX = e.clientX;
      v.pointerY = e.clientY;
      stage.setPointerCapture(e.pointerId);
      stage.classList.add('orbiting');
    });
    stage.addEventListener('pointermove', e => {
      if (!v.orbiting) return;
      const dx = e.clientX - v.pointerX;
      const dy = e.clientY - v.pointerY;
      if (Math.abs(dx) + Math.abs(dy) > 3) orbitMoved = true;
      v.holder.rotation.y += dx * .01;
      v.holder.rotation.x += dy * .01;
      v.pointerX = e.clientX;
      v.pointerY = e.clientY;
    });
    const stopOrbit = e => {
      if (!v.orbiting) return;
      v.orbiting = false;
      if (orbitMoved) suppressClickUntil = performance.now() + 500;
      stage.classList.remove('orbiting');
      if (stage.hasPointerCapture(e.pointerId)) {
        stage.releasePointerCapture(e.pointerId);
      }
      if (!v.lightboxMode) {
        const active = isWithinModelRadius(stage, e);
        activeElement.classList.toggle('model-active', active);
        setOn(v, active);
      }
    };
    stage.addEventListener('pointerup', stopOrbit);
    stage.addEventListener('pointercancel', stopOrbit);
    stage.addEventListener('lostpointercapture', stopOrbit);
  }

  stage.addEventListener('pointermove', e => {
    if (!v.lightboxMode && e.pointerType === 'mouse' && !v.orbiting) {
      const active = isWithinModelRadius(stage, e);
      activeElement.classList.toggle('model-active', active);
      setOn(v, active);
    }
  });
  stage.addEventListener('pointerleave', e => {
    if (!v.lightboxMode && e.pointerType === 'mouse' && !v.orbiting) {
      activeElement.classList.remove('model-active');
      setOn(v, false);
    }
  });
  stage.addEventListener('click', e => {
    if (performance.now() < suppressClickUntil) {
      suppressClickUntil = 0;
      return;
    }
    if (v.lightboxMode) {
      toggleAssemblyExplode(v);
      return;
    }
    if (!activateAnywhere && !isWithinModelRadius(stage, e)) return;
    if (onActivate) {
      onActivate();
    } else if (e.pointerType !== 'mouse') {
      setOn(v, !v.on);
      activeElement.classList.toggle('model-active', v.on);
    }
  });
}

// The animation loop: runs about 60 times per second
(function tick() {
  requestAnimationFrame(tick);
  for (const v of views) {
    if (!v.vis || !v.renderer) continue;

    v.t += (v.target - v.t) * .08;     // ease the explode amount
    v.sc += (v.scT - v.sc) * .08;      // ease the size

    v.model.traverse(obj => {
      if (obj.userData.home) {
        obj.position.copy(obj.userData.home).addScaledVector(obj.userData.ex, v.t);
      }
    });
    v.holder.scale.setScalar(v.sc * v.zoom);
    if (v.spin) v.holder.rotation.y += v.p.id === 'a40' ? .004 : .012;

    v.renderer.render(v.scene, v.cam);
  }
})();


// ---------- Build one full-screen page per project ----------
const slidesWrap = document.getElementById('slides');
const projectDots = document.getElementById('project-dots');
const projectPage = document.getElementById('projects');

PROJECTS.forEach((p, i) => {
  const dot = document.createElement('button');
  dot.className = 'project-dot';
  dot.type = 'button';
  dot.setAttribute('aria-label', `Go to project ${i + 1}: ${p.name}`);
  dot.addEventListener('click', () => {
    projectPage.scrollTo({ top: slide.offsetTop, behavior: 'smooth' });
  });
  projectDots.appendChild(dot);

  // The HTML for one project screen
  const slide = document.createElement('section');
  slide.className = 'slide';
  slide.innerHTML =
    '<div class="stage"></div>' +
    '<div class="cap"><h2></h2><div class="tag"></div></div>';

  // Fill in the text from projects.js
  slide.querySelector('h2').textContent = p.name;
  slide.querySelector('.tag').textContent =
    p.tag + ' · ' + (p.kind === 'assembly' ? 'Assembly' : 'Single part');

  slidesWrap.appendChild(slide);

  // Create the 3D viewer inside this screen
  const stage = slide.querySelector('.stage');
  const v = makeView(stage, p);

  attachModelInteraction(stage, v, slide, () => openProjectDetails(p));

  // Highlight the current project in the navigation dots.
  new IntersectionObserver(
    e => {
      if (e[0].intersectionRatio > .6) {
        projectDots.querySelectorAll('.project-dot').forEach((item, index) => {
          if (index === i) item.setAttribute('aria-current', 'step');
          else item.removeAttribute('aria-current');
        });
      }
    },
    { threshold: [.6] }
  ).observe(slide);
});
