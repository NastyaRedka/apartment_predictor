const DISTRICTS = {
  "Київ":   ["Печерський","Шевченківський","Голосіївський","Оболонський","Подільський","Дарницький","Деснянський","Дніпровський","Святошинський"],
  "Львів":  ["Галицький","Личаківський","Франківський","Сихівський","Залізничний","Шевченківський"],
  "Харків": ["Київський","Шевченківський","Холодногірський","Немишлянський","Московський","Основ'янський"],
  "Дніпро": ["Соборний","Центральний","Новокодацький","Самарський","Шевченківський"],
  "Одеса":  ["Приморський","Київський","Малиновський","Суворовський","Хаджибейський"],
};

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("city").addEventListener("change", function () {
    const sel = document.getElementById("district");
    sel.innerHTML = '<option value="">Оберіть район</option>';
    (DISTRICTS[this.value] || []).forEach(d => {
      const o = document.createElement("option");
      o.value = o.textContent = d;
      sel.appendChild(o);
    });
  });
});

function showStatus(msg) {
  const el = document.getElementById("status-box");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
}

function showResult(price) {
  document.getElementById("result-placeholder").classList.add("hidden");
  document.getElementById("status-box").classList.add("hidden");
  document.getElementById("result-box").classList.remove("hidden");
  document.getElementById("result-price").textContent =
    "$" + Math.round(price).toLocaleString();
}

async function predictSync(formData) {
  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(formData),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Помилка сервера");
  return data;
}

async function predictAsync(formData) {
  const res = await fetch("/api/async/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(formData),
  });
  const { task_id } = await res.json();
  showStatus("⏳ Задачу відправлено в RabbitMQ...");

  return new Promise((resolve, reject) => {
    const interval = setInterval(async () => {
      try {
        const statusRes  = await fetch(`/api/async/status/${task_id}`);
        const statusData = await statusRes.json();
        if (statusData.status === "SUCCESS") {
          clearInterval(interval);
          resolve(statusData);
        } else if (statusData.status === "FAILURE") {
          clearInterval(interval);
          reject(new Error(statusData.error || "Помилка"));
        } else {
          showStatus("⏳ " + (statusData.message || "Обробляється..."));
        }
      } catch (err) {
        clearInterval(interval);
        reject(err);
      }
    }, 2000);
  });
}

async function loadHistory() {
  const wrap = document.getElementById("history-table-wrap");
  if (!wrap) return;
  try {
    const res  = await fetch("/api/history?limit=5");
    const data = await res.json();
    if (!data.length) {
      wrap.innerHTML = '<p class="loading">Історія порожня</p>';
      return;
    }
    let html = "";
    data.forEach(r => {
      html += `
        <div class="history-item">
          <div><strong>${r.city}</strong> · ${r.district}</div>
          <div class="history-meta">${r.area} м² · ${r.rooms} кімн. · ${r.building_type}</div>
          <div class="history-price">$${Math.round(r.predicted_price).toLocaleString()}</div>
        </div>`;
    });
    wrap.innerHTML = html;
  } catch {
    wrap.innerHTML = '<p class="loading">Помилка завантаження</p>';
  }
}

document.addEventListener("DOMContentLoaded", () => {
  loadHistory();

  const form = document.getElementById("predict-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = form.querySelector(".btn") || form.querySelector("button");
    btn.disabled = true;
    btn.textContent = "Рахуємо...";

    document.getElementById("result-placeholder").classList.add("hidden");
    document.getElementById("result-box").classList.add("hidden");
    showStatus("⏳ Відправляємо запит...");

    const formData = {
      city:          form.city.value,
      district:      form.district.value,
      area:          parseFloat(form.area.value),
      rooms:         parseInt(form.rooms.value),
      floor:         parseInt(form.floor.value),
      total_floors:  parseInt(form.total_floors.value),
      building_type: form.building_type.value,
      renovation:    form.renovation.value,
      year:          parseInt(form.year.value),
    };

    try {
      let result;
      try {
        result = await predictAsync(formData);
      } catch {
        showStatus("⏳ RabbitMQ недоступний, прямий запит...");
        result = await predictSync(formData);
      }
      showResult(result.predicted_price);
      loadHistory();
    } catch (err) {
      showStatus("❌ Помилка: " + err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "🔍 Розрахувати ціну";
    }
  });
});
