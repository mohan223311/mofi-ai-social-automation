const pillars = [
  { name: "Practical Tips", color: "var(--blue)" },
  { name: "Direct CTA", color: "var(--amber)" },
  { name: "Educational", color: "var(--green)" },
  { name: "Case Study", color: "var(--violet)" },
  { name: "Thought Leadership", color: "var(--pink)" },
];

const days = [
  { date: "Aug 21", dow: "Fri" },
  { date: "Aug 22", dow: "Sat" },
  { date: "Aug 23", dow: "Sun" },
  { date: "Aug 24", dow: "Mon" },
  { date: "Aug 25", dow: "Tue" },
  { date: "Aug 26", dow: "Wed" },
  { date: "Aug 27", dow: "Thu" },
  { date: "Aug 28", dow: "Fri" },
  { date: "Aug 29", dow: "Sat" },
  { date: "Aug 30", dow: "Sun" },
  { date: "Aug 31", dow: "Mon" },
  { date: "Sep 1", dow: "Tue" },
  { date: "Sep 2", dow: "Wed" },
  { date: "Sep 3", dow: "Thu" },
];

function toast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("visible");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => el.classList.remove("visible"), 2600);
}

function renderDayGrid() {
  const grid = document.getElementById("dayGrid");
  grid.innerHTML = "";

  days.forEach((d, i) => {
    const pillar = pillars[i % pillars.length];
    const card = document.createElement("div");
    card.className = "day-card" + (i === 0 ? " ready day1" : "");
    card.style.setProperty("--accent", pillar.color);

    if (i === 0) {
      card.innerHTML = `
        <div class="date-row">
          <span class="date">${d.date}</span>
          <span class="dow">${d.dow}</span>
        </div>
        <span class="day-badge ready">Day 1 &middot; Generated</span>

        <div class="preview-row" id="day1Preview">
          <img class="preview-thumb" src="/assets/day1/image1_0.png" alt="Day 1 image 1">
          <img class="preview-thumb" src="/assets/day1/image2_0.png" alt="Day 1 image 2">
          <video class="preview-thumb video" src="/assets/day1/video.mp4" muted loop autoplay playsinline></video>
        </div>

        <button class="btn btn-post" id="postDay1Btn">Post to Instagram + LinkedIn</button>
        <div class="log-panel" id="day1Log"></div>
      `;
      grid.appendChild(card);
      wireDay1Post();
      return;
    }

    card.innerHTML = `
      <div class="date-row">
        <span class="date">${d.date}</span>
        <span class="dow">${d.dow}</span>
      </div>
      <span class="day-badge">${pillar.name}</span>

      <div class="field">
        <label class="field-label">Image 1 topic</label>
        <input type="text" placeholder="e.g. Book a Demo corporate visual">
      </div>
      <div class="field">
        <label class="field-label">Image 2 topic</label>
        <input type="text" placeholder="e.g. Quote card — practical AI tip">
      </div>
      <div class="field">
        <label class="field-label">Video topic</label>
        <input type="text" placeholder="e.g. What is an AI Agent?">
      </div>

      <button class="btn btn-generate">Generate</button>
      <div class="gen-note"></div>
    `;

    const genBtn = card.querySelector(".btn-generate");
    const note = card.querySelector(".gen-note");
    genBtn.addEventListener("click", () => {
      genBtn.disabled = true;
      genBtn.textContent = "Queued…";
      note.textContent = "Demo mode — generation wiring comes next";
      toast(`Queued ${d.date} for generation (demo)`);
      setTimeout(() => {
        genBtn.disabled = false;
        genBtn.textContent = "Generate";
      }, 1400);
    });

    grid.appendChild(card);
  });
}

function wireDay1Post() {
  const btn = document.getElementById("postDay1Btn");
  const log = document.getElementById("day1Log");

  btn.addEventListener("click", () => {
    btn.disabled = true;
    btn.textContent = "Posting…";
    log.classList.add("visible");
    log.innerHTML = "";

    const addLine = (text, status) => {
      const line = document.createElement("div");
      line.className = "log-line status-" + status;
      line.textContent = text;
      log.appendChild(line);
      log.scrollTop = log.scrollHeight;
    };

    const source = new EventSource("/api/post/day1");

    source.onmessage = (evt) => {
      const payload = JSON.parse(evt.data);
      addLine(payload.message, payload.status);

      if (payload.step === "done") {
        btn.disabled = false;
        btn.textContent = "Post to Instagram + LinkedIn";
        toast("Day 1 posting finished — see log");
        source.close();
      }
      if (payload.status === "error" && payload.step === "config") {
        btn.disabled = false;
        btn.textContent = "Post to Instagram + LinkedIn";
        source.close();
      }
    };

    source.onerror = () => {
      addLine("Connection to server lost.", "error");
      btn.disabled = false;
      btn.textContent = "Post to Instagram + LinkedIn";
      source.close();
    };
  });
}

function renderCalendar() {
  const grid = document.getElementById("calendarGrid");
  const year = 2026, month = 7; // August (0-indexed)
  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  grid.innerHTML = "";
  for (let i = 0; i < firstDay; i++) {
    const empty = document.createElement("div");
    empty.className = "cal-cell empty";
    grid.appendChild(empty);
  }

  for (let day = 1; day <= daysInMonth; day++) {
    const cell = document.createElement("div");
    cell.className = "cal-cell";
    cell.innerHTML = `<span>${day}</span>`;
    cell.addEventListener("click", () => {
      const scheduled = cell.classList.toggle("scheduled");
      const timeVal = document.getElementById("defaultTime").value || "09:00";
      if (scheduled) {
        cell.innerHTML = `<span>${day}</span><span class="cal-time">${timeVal}</span>`;
      } else {
        cell.innerHTML = `<span>${day}</span>`;
      }
    });
    grid.appendChild(cell);
  }
}

renderDayGrid();
renderCalendar();
