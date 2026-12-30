const photo = document.querySelector('#photo');
const preview = document.querySelector('#preview');
const anchor = document.querySelector('#anchor');
let mood = '', occasion = '', outerwear = 'no', previewUrl = '';
photo.addEventListener('change', () => {
  if (!photo.files[0]) return;
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = URL.createObjectURL(photo.files[0]);
  preview.src = previewUrl;
  preview.style.display = 'block';
  anchor.value = '';
});
anchor.addEventListener('change', () => {
  if (anchor.value) {
    photo.value = '';
    preview.style.display = 'none';
  }
});
document.querySelectorAll('[data-group] button:not(.other)').forEach(button => {
  button.addEventListener('click', () => {
    const group = button.closest('[data-group]');
    group.querySelectorAll('button').forEach(b => b.classList.toggle('selected', b === button));
    if (group.dataset.group === 'mood') mood = button.textContent.trim();
    else {
      occasion = button.dataset.value || '';
      document.querySelector('#customOccasion').value = '';
    }
  });
});
document.querySelectorAll('[data-outer]').forEach(button => button.addEventListener('click', () => {
  outerwear = button.dataset.outer;
  document.querySelectorAll('[data-outer]').forEach(b => b.classList.toggle('selected', b === button));
}));
document.querySelector('#submit').addEventListener('click', async () => {
  const status = document.querySelector('#status');
  if (!photo.files[0] && !anchor.value) {
    status.textContent = 'Choose a wardrobe piece or upload a photo first.';
    return;
  }
  status.textContent = 'Finding combinations in your closet…';
  const button = document.querySelector('#submit');
  button.disabled = true;
  try {
    const form = new FormData();
    if (photo.files[0]) form.append('image', photo.files[0]);
    form.append('anchor_id', anchor.value);
    form.append('category', document.querySelector('#photoCategory').value);
    form.append('mood', mood);
    form.append('occasion', document.querySelector('#customOccasion').value.trim() || occasion);
    form.append('outerwear', outerwear);
    const response = await fetch('/recommendations/from-photo', {method: 'POST', body: form});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not generate outfits');
    const file = photo.files[0];
    const source = file ? await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    }) : '';
    sessionStorage.setItem('closetResult', JSON.stringify({data, mood, occasion: form.get('occasion'), outerwear, photo: source}));
    location.href = '/results';
  } catch (error) {
    status.textContent = error.name === 'QuotaExceededError' ? 'Photo is too large for browser storage. Try a smaller photo.' : error.message;
    button.disabled = false;
  }
});
