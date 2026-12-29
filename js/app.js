(function () {
  const opening = document.getElementById("opening");
  const home = document.getElementById("home");
  const engagement = document.getElementById("engagement");
  const wedding = document.getElementById("wedding");
  const openBtn = document.getElementById("openInvite");
  const musicToggle = document.getElementById("musicToggle");
  const music = new WeddingMusic();
  const views = { home, engagement, wedding };

  const EVENTS = {
    engagement: {
      title: "Engagement of Nikunj & Anshika",
      start: "20270207T140000",
      end: "20270207T170000",
      location: "VVIP Suites, Raj Nagar Extension, Ghaziabad",
      details: "Engagement ceremony of Nikunj and Anshika.",
    },
    wedding: {
      title: "Wedding of Nikunj & Anshika",
      start: "20270210T200000",
      end: "20270210T230000",
      location: "Sukh Sagar, Ghaziabad",
      details: "Wedding ceremony of Nikunj and Anshika.",
    },
  };

  function showView(name) {
    Object.values(views).forEach((el) => el.classList.add("hidden"));
    views[name].classList.remove("hidden");
    if (name === "home") home.classList.add("reveal");
    window.scrollTo({ top: 0, behavior: "smooth" });
    history.replaceState(null, "", name === "home" ? "#home" : "#" + name);
  }

  async function startMusic() {
    try {
      await music.start();
      musicToggle.setAttribute("aria-pressed", "true");
      musicToggle.setAttribute("aria-label", "Pause wedding music");
    } catch (err) {
      console.warn("Music could not start", err);
    }
  }

  openBtn.addEventListener("click", async () => {
    opening.classList.add("opened");
    await startMusic();
    setTimeout(() => {
      opening.classList.add("hidden");
      showView("home");
    }, 1500);
  });

  document.querySelectorAll("[data-open]").forEach((btn) => {
    btn.addEventListener("click", () => showView(btn.dataset.open));
  });

  document.querySelectorAll("[data-back]").forEach((btn) => {
    btn.addEventListener("click", () => showView("home"));
  });

  musicToggle.addEventListener("click", async () => {
    if (music.playing) {
      music.stop();
      musicToggle.setAttribute("aria-pressed", "false");
      musicToggle.setAttribute("aria-label", "Play wedding music");
    } else {
      await startMusic();
    }
  });

  document.querySelectorAll("[data-calendar]").forEach((btn) => {
    btn.addEventListener("click", () => downloadCalendar(btn.dataset.calendar));
  });

  function downloadCalendar(kind) {
    const ev = EVENTS[kind];
    const ics = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//Nikunj Anshika Wedding//EN",
      "BEGIN:VEVENT",
      "DTSTAMP:20261230T000000Z",
      "DTSTART;TZID=Asia/Kolkata:" + ev.start,
      "DTEND;TZID=Asia/Kolkata:" + ev.end,
      "SUMMARY:" + ev.title,
      "LOCATION:" + ev.location,
      "DESCRIPTION:" + ev.details,
      "END:VEVENT",
      "END:VCALENDAR",
    ].join("\r\n");
    const blob = new Blob([ics], { type: "text/calendar" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = kind + "-nikunj-anshika.ics";
    a.click();
    URL.revokeObjectURL(url);
  }

  function updateCountdowns() {
    document.querySelectorAll("[data-countdown]").forEach((box) => {
      const target = new Date(box.dataset.countdown).getTime();
      const diff = Math.max(0, target - Date.now());
      const days = Math.floor(diff / 86400000);
      const hours = Math.floor((diff % 86400000) / 3600000);
      const mins = Math.floor((diff % 3600000) / 60000);
      const secs = Math.floor((diff % 60000) / 1000);
      box.querySelector('[data-unit="days"]').textContent = String(days);
      box.querySelector('[data-unit="hours"]').textContent = String(hours).padStart(2, "0");
      box.querySelector('[data-unit="mins"]').textContent = String(mins).padStart(2, "0");
      box.querySelector('[data-unit="secs"]').textContent = String(secs).padStart(2, "0");
    });
  }

  updateCountdowns();
  setInterval(updateCountdowns, 1000);

  /* Falling marigold petals */
  const canvas = document.getElementById("petalCanvas");
  const ctx = canvas.getContext("2d");
  const petals = [];
  const colors = ["#e07a2f", "#d4af37", "#c45a18", "#f0b429", "#f3d1a0", "#b4531a"];

  function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  }

  function spawnPetal() {
    petals.push({
      x: Math.random() * canvas.width,
      y: -20,
      r: 5 + Math.random() * 8,
      s: 0.4 + Math.random() * 1.1,
      a: Math.random() * Math.PI,
      w: 0.01 + Math.random() * 0.03,
      sway: 0.6 + Math.random() * 1.2,
      color: colors[Math.floor(Math.random() * colors.length)],
      rot: Math.random() * Math.PI,
    });
  }

  function drawPetal(p) {
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(p.rot);
    ctx.globalAlpha = 0.78;
    const grad = ctx.createRadialGradient(0, p.r * 0.2, 0.4, 0, 0, p.r);
    grad.addColorStop(0, "#f6dc78");
    grad.addColorStop(0.45, p.color);
    grad.addColorStop(1, "#8a3d12");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(0, -p.r);
    ctx.bezierCurveTo(p.r * 0.7, -p.r * 0.45, p.r * 0.55, p.r * 0.55, 0, p.r);
    ctx.bezierCurveTo(-p.r * 0.55, p.r * 0.55, -p.r * 0.7, -p.r * 0.45, 0, -p.r);
    ctx.fill();
    ctx.restore();
  }

  function tick() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (petals.length < 42 && Math.random() > 0.55) spawnPetal();
    for (let i = petals.length - 1; i >= 0; i--) {
      const p = petals[i];
      p.y += p.s;
      p.a += p.w;
      p.x += Math.sin(p.a) * p.sway;
      p.rot += 0.01;
      drawPetal(p);
      if (p.y > canvas.height + 20) petals.splice(i, 1);
    }
    requestAnimationFrame(tick);
  }

  window.addEventListener("resize", resize);
  resize();
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    tick();
  }

  const hash = location.hash.replace("#", "");
  if (hash === "engagement" || hash === "wedding") {
    opening.classList.add("hidden");
    showView(hash);
  }
})();
