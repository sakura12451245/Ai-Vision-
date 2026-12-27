const $ = (id) => document.getElementById(id);
let photo = null;   // уменьшенное фото, готовое к отправке
let busy = false;

function update() {
  $("describe").disabled = $("price").disabled = busy || !photo;
}

// Уменьшаем фото до 1600 px и переводим в JPEG: быстрее и дешевле
async function choose(event) {
  const file = event.target.files[0];
  event.target.value = "";          // чтобы то же фото можно было выбрать снова
  if (!file) return;
  photo = null;
  update();
  try {
    const img = new Image();
    img.src = URL.createObjectURL(file);
    await img.decode();
    const k = Math.min(1, 1600 / Math.max(img.width, img.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(img.width * k);
    canvas.height = Math.round(img.height * k);
    canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
    URL.revokeObjectURL(img.src);
    photo = await new Promise((done) => canvas.toBlob(done, "image/jpeg", 0.85));
    $("preview").src = canvas.toDataURL("image/jpeg", 0.85);
    $("preview").hidden = false;
    $("hint").hidden = true;
    $("status").textContent = "Фото готово. Выбери действие.";
    $("answer").textContent = "";
    $("sources").replaceChildren();
  } catch {
    $("status").textContent = "Не получилось открыть фото. Выбери другое.";
  }
  update();
}

async function send(mode) {
  const form = new FormData();
  form.append("photo", photo, "photo.jpg");
  form.append("mode", mode);
  form.append("password", $("password").value);
  busy = true;
  update();
  $("camera").disabled = $("gallery").disabled = true;
  $("status").textContent = mode === "price" ? "Ищу цены, это может занять минуту..." : "Смотрю на фото...";
  $("answer").textContent = "";
  $("sources").replaceChildren();
  try {
    const response = await fetch("/analyze", { method: "POST", body: form });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    $("status").textContent = "";
    $("answer").textContent = data.text;
    for (const source of data.sources) {
      const link = document.createElement("a");
      link.href = source.url;
      link.textContent = source.title;
      link.target = "_blank";
      const item = document.createElement("li");
      item.append(link);
      $("sources").append(item);
    }
  } catch (error) {
    $("status").textContent = error instanceof SyntaxError || error instanceof TypeError
      ? "Нет связи с сервером. Попробуй ещё раз." : error.message;
  }
  busy = false;
  $("camera").disabled = $("gallery").disabled = false;
  update();
}

$("camera").onchange = $("gallery").onchange = choose;
$("describe").onclick = () => send("describe");
$("price").onclick = () => send("price");
