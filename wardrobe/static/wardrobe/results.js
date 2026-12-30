const state = JSON.parse(sessionStorage.getItem('closetResult') || '{}');
if (!state.data) location.href = '/';
else {
  const img = document.querySelector('#sourcePhoto');
  if (state.photo) img.src = state.photo;
  else img.hidden = true;
  const tags = document.querySelector('#choiceTags');
  [state.mood, state.occasion, state.outerwear === 'no' ? 'no outerwear' : 'outerwear'].filter(Boolean).forEach(value => {
    const tag = document.createElement('span');
    tag.className = 'tag'; tag.textContent = value; tags.append(tag);
  });
  const root = document.querySelector('#resultList');
  const outfits = state.data.outfits || [];
  if (!outfits.length) {
    const heading = document.createElement('h2'); heading.textContent = 'No complete combinations yet'; root.append(heading);
    const message = document.createElement('p'); message.textContent = 'Add a top and bottom or a dress to your wardrobe, including any pieces needed to pair with your choice.'; root.append(message);
    const link = document.createElement('a'); link.href = '/wardrobe'; link.textContent = 'Visit my wardrobe ↗'; root.append(link);
  }
  if (state.data.vision_used) {
    const note = document.createElement('p');
    note.textContent = `Local vision analysis · Suggested style: ${state.data.suggested_style}`;
    root.append(note);
  }
  outfits.forEach((outfit, index) => {
    const heading = document.createElement('h2');
    heading.textContent = `Outfit ${index + 1} · ${outfit.score}/100`;
    root.append(heading);
    const detail = document.createElement('p');
    const b = outfit.breakdown;
    if (b) detail.textContent = `Color ${b.color} · Style ${b.style} · Occasion ${b.occasion}${b.visual != null ? ` · Visual ${b.visual}` : ''}`;
    root.append(detail);
    const row = document.createElement('div'); row.className = 'result-card';
    outfit.items.forEach(item => {
      const card = document.createElement('article'); card.className = 'item';
      if (item.image_url) {
        const image = document.createElement('img'); image.src = item.image_url; image.alt = item.name; card.append(image);
      } else {
        const placeholder = document.createElement('div'); placeholder.className = 'item-placeholder'; placeholder.textContent = item.category; card.append(placeholder);
      }
      const label = document.createElement('p'); label.textContent = item.name; card.append(label); row.append(card);
    });
    root.append(row);
  });
}
