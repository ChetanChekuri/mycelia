(function(){var q=document.getElementById('q');if(!q)return;var rows=[].slice.call(document.querySelectorAll('#appendix tbody tr'));
var out=document.getElementById('q-count');q.addEventListener('input',function(){var t=q.value.toLowerCase();var n=0;
rows.forEach(function(r){var hit=!t||r.textContent.toLowerCase().indexOf(t)>=0;r.hidden=!hit;if(hit)n++;});
out.textContent=n+' of '+rows.length+' shown';});})();
