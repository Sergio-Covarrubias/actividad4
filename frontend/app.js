(function () {
  "use strict";

  function apiBase() {
    const u = window.API_BASE_URL || "";
    return u.replace(/\/$/, "");
  }

  function toast(msg, type) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.className = "show " + (type === "ok" ? "ok" : "error");
    clearTimeout(el._t);
    el._t = setTimeout(function () {
      el.classList.remove("show");
    }, 4500);
  }

  function detailMessage(data) {
    if (!data) return "Error";
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail))
      return data.detail.map(function (d) {
        return d.msg || JSON.stringify(d);
      }).join("; ");
    return JSON.stringify(data);
  }

  async function api(path, options) {
    const url = apiBase() + path;
    const opts = Object.assign({ headers: {} }, options);
    if (opts.body && typeof opts.body === "object" && !(opts.body instanceof FormData)) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    const res = await fetch(url, opts);
    const text = await res.text();
    let data = null;
    if (text) {
      try {
        data = JSON.parse(text);
      } catch {
        data = { detail: text };
      }
    }
    if (!res.ok) {
      const err = new Error(detailMessage(data) || res.statusText);
      err.status = res.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  function setGenreListLoading(loading) {
    const loader = document.getElementById("genre-list-loader");
    const wrap = document.getElementById("genre-table-wrap");
    const tbl = wrap ? wrap.querySelector(".data-table") : null;
    if (!loader || !tbl) return;
    loader.classList.toggle("hidden", !loading);
    loader.setAttribute("aria-hidden", loading ? "false" : "true");
    wrap.setAttribute("aria-busy", loading ? "true" : "false");
    tbl.classList.toggle("is-loading", loading);
  }

  function setMovieListLoading(loading) {
    const loader = document.getElementById("movie-list-loader");
    const wrap = document.getElementById("movie-table-wrap");
    const tbl = wrap ? wrap.querySelector(".data-table") : null;
    if (!loader || !tbl) return;
    loader.classList.toggle("hidden", !loading);
    loader.setAttribute("aria-hidden", loading ? "false" : "true");
    wrap.setAttribute("aria-busy", loading ? "true" : "false");
    tbl.classList.toggle("is-loading", loading);
  }

  let actorsList = [];

  function tab(name) {
    document.getElementById("view-genres").classList.toggle("hidden", name !== "genres");
    document.getElementById("view-movies").classList.toggle("hidden", name !== "movies");
    document.getElementById("tab-genres").classList.toggle("active", name === "genres");
    document.getElementById("tab-movies").classList.toggle("active", name === "movies");
    if (name === "movies") {
      (async function () {
        setMovieListLoading(true);
        try {
          await refreshGenreSelects();
          if (!actorsList.length) await loadActors();
          await loadMoviesTable({ showLoader: false });
        } catch (e) {
          toast(e.message, "error");
        } finally {
          setMovieListLoading(false);
        }
      })();
    }
  }

  document.getElementById("tab-genres").addEventListener("click", function () {
    tab("genres");
  });
  document.getElementById("tab-movies").addEventListener("click", function () {
    tab("movies");
  });

  /* ----- Géneros ----- */
  async function loadGenresTable() {
    setGenreListLoading(true);
    try {
      const q = document.getElementById("genre-q").value.trim();
      const qs = q ? "?q=" + encodeURIComponent(q) : "";
      const list = await api("/api/genres" + qs);
      const tb = document.getElementById("genre-tbody");
      tb.innerHTML = "";
      list.forEach(function (g) {
        const tr = document.createElement("tr");
        tr.innerHTML =
          "<td>" +
          escapeHtml(g.name) +
          "</td><td><code>" +
          escapeHtml(g.id) +
          "</code></td><td>" +
          '<button type="button" class="ghost" data-edit-genre="' +
          escapeAttr(g.id) +
          '">Editar</button> ' +
          '<button type="button" class="ghost danger" data-del-genre="' +
          escapeAttr(g.id) +
          '">Eliminar</button></td>';
        tb.appendChild(tr);
      });
      tb.querySelectorAll("[data-edit-genre]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          startEditGenre(btn.getAttribute("data-edit-genre"));
        });
      });
      tb.querySelectorAll("[data-del-genre]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          deleteGenre(btn.getAttribute("data-del-genre"));
        });
      });
    } finally {
      setGenreListLoading(false);
    }
  }

  function escapeHtml(s) {
    const d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  }
  function escapeAttr(s) {
    return s.replace(/"/g, "&quot;");
  }

  function resetGenreForm() {
    document.getElementById("genre-form-title").textContent = "Nuevo género";
    document.getElementById("genre-name").value = "";
    document.getElementById("genre-edit-id").value = "";
    document.getElementById("genre-cancel").classList.add("hidden");
  }

  function startEditGenre(id) {
    const row = Array.from(document.querySelectorAll("#genre-tbody tr")).find(function (tr) {
      return tr.querySelector("code") && tr.querySelector("code").textContent === id;
    });
    const name = row ? row.cells[0].textContent : "";
    document.getElementById("genre-form-title").textContent = "Editar género";
    document.getElementById("genre-edit-id").value = id;
    document.getElementById("genre-name").value = name;
    document.getElementById("genre-cancel").classList.remove("hidden");
  }

  async function deleteGenre(id) {
    if (!confirm("¿Eliminar este género?")) return;
    try {
      await api("/api/genres/" + id, { method: "DELETE" });
      toast("Género eliminado", "ok");
      await loadGenresTable();
      await refreshGenreSelects();
    } catch (e) {
      toast(e.message, "error");
    }
  }

  document.getElementById("genre-search").addEventListener("click", loadGenresTable);
  document.getElementById("genre-clear").addEventListener("click", function () {
    document.getElementById("genre-q").value = "";
    loadGenresTable();
  });
  document.getElementById("genre-save").addEventListener("click", async function () {
    const name = document.getElementById("genre-name").value.trim();
    if (!name) {
      toast("El nombre es obligatorio", "error");
      return;
    }
    const editId = document.getElementById("genre-edit-id").value;
    try {
      if (editId) {
        await api("/api/genres/" + editId, { method: "PUT", body: { name: name } });
        toast("Género actualizado", "ok");
      } else {
        await api("/api/genres", { method: "POST", body: { name: name } });
        toast("Género creado", "ok");
      }
      resetGenreForm();
      await loadGenresTable();
      await refreshGenreSelects();
    } catch (e) {
      toast(e.message, "error");
    }
  });
  document.getElementById("genre-cancel").addEventListener("click", resetGenreForm);

  /* ----- Películas ----- */
  async function loadActors() {
    actorsList = await api("/api/actors");
  }

  async function refreshGenreSelects() {
    const list = await api("/api/genres");
    const filt = document.getElementById("movie-filter-genre");
    const cur = filt.value;
    filt.innerHTML = '<option value="">(todos)</option>';
    const multi = document.getElementById("movie-genre-ids");
    const selected = new Set(Array.from(multi.selectedOptions).map(function (o) {
      return o.value;
    }));
    multi.innerHTML = "";
    list.forEach(function (g) {
      const o1 = document.createElement("option");
      o1.value = g.id;
      o1.textContent = g.name;
      filt.appendChild(o1.cloneNode(true));

      const o2 = document.createElement("option");
      o2.value = g.id;
      o2.textContent = g.name;
      if (selected.has(g.id)) o2.selected = true;
      multi.appendChild(o2);
    });
    filt.value = cur;
  }

  function addCastRow(actorId, role) {
    const wrap = document.createElement("div");
    wrap.className = "cast-row";
    const sel = document.createElement("select");
    sel.className = "cast-actor";
    const opt0 = document.createElement("option");
    opt0.value = "";
    opt0.textContent = "(actor)";
    sel.appendChild(opt0);
    actorsList.forEach(function (a) {
      const o = document.createElement("option");
      o.value = a.id;
      o.textContent = a.name;
      if (a.id === actorId) o.selected = true;
      sel.appendChild(o);
    });
    const inp = document.createElement("input");
    inp.type = "text";
    inp.placeholder = "Personaje";
    inp.className = "cast-role";
    inp.value = role || "";
    const rm = document.createElement("button");
    rm.type = "button";
    rm.className = "ghost danger";
    rm.textContent = "Quitar";
    rm.addEventListener("click", function () {
      wrap.remove();
    });
    wrap.appendChild(sel);
    wrap.appendChild(inp);
    wrap.appendChild(rm);
    document.getElementById("cast-container").appendChild(wrap);
  }

  document.getElementById("cast-add").addEventListener("click", function () {
    if (!actorsList.length) {
      loadActors().then(function () {
        addCastRow("", "");
      });
      return;
    }
    addCastRow("", "");
  });

  function collectCastPayload() {
    const rows = document.querySelectorAll("#cast-container .cast-row");
    const cast = [];
    rows.forEach(function (row) {
      const aid = row.querySelector(".cast-actor").value;
      const role = row.querySelector(".cast-role").value.trim();
      if (aid && role) cast.push({ actor_id: aid, role: role });
    });
    return cast;
  }

  function collectGenreIds() {
    const sel = document.getElementById("movie-genre-ids");
    return Array.from(sel.selectedOptions).map(function (o) {
      return o.value;
    });
  }

  async function loadMoviesTable(options) {
    const showLoader = !options || options.showLoader !== false;
    if (showLoader) setMovieListLoading(true);
    try {
      const q = document.getElementById("movie-q").value.trim();
      const gid = document.getElementById("movie-filter-genre").value;
      let path = "/api/movies";
      const params = [];
      if (q) params.push("q=" + encodeURIComponent(q));
      if (gid) params.push("genre_id=" + encodeURIComponent(gid));
      if (params.length) path += "?" + params.join("&");
      const list = await api(path);
      const tb = document.getElementById("movie-tbody");
      tb.innerHTML = "";
      list.forEach(function (m) {
        const chips =
          (m.genres || [])
            .map(function (g) {
              return '<span class="chip">' + escapeHtml(g.name) + "</span>";
            })
            .join("") || "—";
        const tr = document.createElement("tr");
        tr.innerHTML =
          "<td>" +
          escapeHtml(m.title) +
          "</td><td>" +
          (m.year != null ? escapeHtml(String(m.year)) : "—") +
          '</td><td><div class="chips">' +
          chips +
          '</div></td><td><button type="button" class="ghost" data-edit-movie="' +
          escapeAttr(m.id) +
          '">Editar</button> ' +
          '<button type="button" class="ghost danger" data-del-movie="' +
          escapeAttr(m.id) +
          '">Eliminar</button></td>';
        tb.appendChild(tr);
      });
      tb.querySelectorAll("[data-edit-movie]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          startEditMovie(btn.getAttribute("data-edit-movie"));
        });
      });
      tb.querySelectorAll("[data-del-movie]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          deleteMovie(btn.getAttribute("data-del-movie"));
        });
      });
    } finally {
      if (showLoader) setMovieListLoading(false);
    }
  }

  function resetMovieForm() {
    document.getElementById("movie-form-title").textContent = "Nueva película";
    document.getElementById("movie-edit-id").value = "";
    document.getElementById("movie-title").value = "";
    document.getElementById("movie-sku").value = "";
    document.getElementById("movie-year").value = "";
    document.getElementById("movie-list-price").value = "";
    document.getElementById("movie-summary").value = "";
    Array.from(document.getElementById("movie-genre-ids").options).forEach(function (o) {
      o.selected = false;
    });
    document.getElementById("cast-container").innerHTML = "";
    document.getElementById("movie-cancel").classList.add("hidden");
  }

  async function startEditMovie(id) {
    if (!actorsList.length) await loadActors();
    const m = await api("/api/movies/" + id);
    document.getElementById("movie-form-title").textContent = "Editar película";
    document.getElementById("movie-edit-id").value = m.id;
    document.getElementById("movie-title").value = m.title || "";
    document.getElementById("movie-sku").value = m.sku || "";
    document.getElementById("movie-year").value = m.year != null ? m.year : "";
    document.getElementById("movie-list-price").value = m.list_price != null ? m.list_price : "";
    document.getElementById("movie-summary").value = m.summary || "";
    const gsel = document.getElementById("movie-genre-ids");
    const gset = new Set(m.genre_ids || []);
    Array.from(gsel.options).forEach(function (o) {
      o.selected = gset.has(o.value);
    });
    document.getElementById("cast-container").innerHTML = "";
    (m.cast || []).forEach(function (line) {
      addCastRow(line.actor_id, line.role);
    });
    document.getElementById("movie-cancel").classList.remove("hidden");
    tab("movies");
  }

  async function deleteMovie(id) {
    if (!confirm("¿Eliminar esta película?")) return;
    try {
      await api("/api/movies/" + id, { method: "DELETE" });
      toast("Película eliminada", "ok");
      await loadMoviesTable();
    } catch (e) {
      toast(e.message, "error");
    }
  }

  document.getElementById("movie-search").addEventListener("click", function () {
    loadMoviesTable().catch(function (e) {
      toast(e.message, "error");
    });
  });
  document.getElementById("movie-clear").addEventListener("click", function () {
    document.getElementById("movie-q").value = "";
    document.getElementById("movie-filter-genre").value = "";
    loadMoviesTable().catch(function (e) {
      toast(e.message, "error");
    });
  });

  document.getElementById("movie-save").addEventListener("click", async function () {
    const title = document.getElementById("movie-title").value.trim();
    if (!title) {
      toast("El título es obligatorio", "error");
      return;
    }
    const body = {
      title: title,
      sku: document.getElementById("movie-sku").value.trim() || null,
      year: numOrNull(document.getElementById("movie-year").value),
      list_price: numOrNull(document.getElementById("movie-list-price").value),
      summary: document.getElementById("movie-summary").value.trim() || null,
      genre_ids: collectGenreIds(),
      cast: collectCastPayload(),
    };
    const editId = document.getElementById("movie-edit-id").value;
    try {
      if (editId) {
        await api("/api/movies/" + editId, { method: "PUT", body: body });
        toast("Película actualizada", "ok");
      } else {
        await api("/api/movies", { method: "POST", body: body });
        toast("Película creada", "ok");
      }
      resetMovieForm();
      await loadMoviesTable();
    } catch (e) {
      toast(e.message, "error");
    }
  });

  document.getElementById("movie-cancel").addEventListener("click", resetMovieForm);

  function numOrNull(v) {
    if (v === "" || v == null) return null;
    const n = Number(v);
    return Number.isFinite(n) ? n : null;
  }

  /* init */
  loadGenresTable().catch(function (e) {
    toast(e.message, "error");
  });
})();
