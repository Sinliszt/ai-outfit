(() => {
  const input = document.querySelector('#wardrobePhoto');
  const form = document.querySelector('#addPiece');
  const status = document.querySelector('#photoStatus');
  if (!input || !form) return;
  const submit = form.querySelector('[type="submit"]');
  let current = 0;
  input.addEventListener('change', async () => {
    const file = input.files[0];
    const requestId = ++current;
    if (!file) { submit.disabled = false; status.textContent = ''; return; }
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 8 * 1024 * 1024) {
      status.textContent = 'Choose a JPEG, PNG, or WebP photo up to 8 MB.';
      submit.disabled = true;
      return;
    }
    status.textContent = 'Analyzing your photo locally…';
    submit.disabled = true;
    const data = new FormData();
    data.append('image', file);
    try {
      const response = await fetch('/wardrobe/analyze', {method: 'POST', body: data});
      const result = await response.json();
      if (requestId !== current) return;
      if (!response.ok) throw new Error(result.error || 'Could not analyze photo');
      ['name', 'category', 'color', 'style'].forEach(field => { form.elements[field].value = result[field] || ''; });
      status.textContent = 'Details suggested. You can edit them before saving.';
    } catch (error) {
      if (requestId !== current) return;
      status.textContent = error.message + ' You can enter the details manually.';
    } finally {
      if (requestId === current) submit.disabled = false;
    }
  });
})();
