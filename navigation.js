// Add future pages by adding a data-page link and matching page-<id> section.
(() => {
 const sidebar=document.getElementById('sidebar'),button=document.getElementById('menu-toggle');
 function close(){sidebar.classList.remove('open');button.setAttribute('aria-expanded','false')}
 const links=[...document.querySelectorAll('[data-page]')],pages=links.map(link=>link.dataset.page);
 function route(){const name=location.hash.slice(1).split('?')[0]||'pokedex';const page=pages.includes(name)?name:'pokedex';for(const id of pages)document.getElementById('page-'+id).hidden=id!==page;for(const a of document.querySelectorAll('[data-page]')){if(a.dataset.page===page)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}document.title=(links.find(link=>link.dataset.page===page)?.querySelector('span')?.textContent||'Quetzal')+' · Quetzal Reference';close()}
 button.addEventListener('click',()=>{const open=sidebar.classList.toggle('open');button.setAttribute('aria-expanded',String(open))});document.addEventListener('keydown',event=>{if(event.key==='Escape')close()});window.addEventListener('hashchange',route);route();
})();
