(() => {
  const input = document.querySelector('#photo, #wardrobePhoto');
  const area = document.querySelector('#dropzone, #wardrobeDrop');
  if (!input || !area) return;
  const status = document.querySelector('#photoStatus, #status');
  const allowed = ['image/jpeg', 'image/png', 'image/webp'];
  function accept(file) {
    if (!file) return;
    if (!allowed.includes(file.type) || file.size > 8 * 1024 * 1024) {
      if (status) status.textContent = 'Please use a JPEG, PNG, or WebP image up to 8 MB.';
      return;
    }
    const transfer = new DataTransfer();
    const named = file.name ? file : new File([file], 'pasted-image.png', {type: file.type});
    transfer.items.add(named);
    input.files = transfer.files;
    input.dispatchEvent(new Event('change', {bubbles: true}));
    if (status) status.textContent = '';
  }
  ['dragenter', 'dragover'].forEach(type => area.addEventListener(type, event => {
    event.preventDefault();
    area.classList.add('drag-active');
    if (event.dataTransfer) event.dataTransfer.dropEffect = 'copy';
  }));
  area.addEventListener('dragleave', event => {
    if (!area.contains(event.relatedTarget)) area.classList.remove('drag-active');
  });
  area.addEventListener('drop', event => {
    event.preventDefault();
    area.classList.remove('drag-active');
    accept(Array.from(event.dataTransfer.files).find(file => file.type.startsWith('image/')));
  });
  document.addEventListener('paste', event => {
    const file = Array.from(event.clipboardData?.items || [])
      .find(item => item.kind === 'file' && item.type.startsWith('image/'))?.getAsFile();
    if (file) {
      event.preventDefault();
      accept(file);
    }
  });
  const preview = document.querySelector('#wardrobePreview');
  const prompt = document.querySelector('#wardrobePrompt');
  let url;
  if (preview) input.addEventListener('change', () => {
    if (url) URL.revokeObjectURL(url);
    if (!input.files[0]) { preview.hidden = true; return; }
    url = URL.createObjectURL(input.files[0]);
    preview.src = url;
    preview.hidden = false;
    if (prompt) prompt.textContent = input.files[0].name;
  });
})();
