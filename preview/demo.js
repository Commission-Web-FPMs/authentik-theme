// Données statiques uniquement. Aucun formulaire ou appel réseau.
const find = selector => document.querySelector(selector);
const mode = find("select");
const system = matchMedia("(prefers-color-scheme: dark)");

function applyMode() {
    const dark = mode.value === "auto" ? system.matches : mode.value === "dark";
    document.documentElement.dataset.theme = mode.value;
    find("#brand").src = dark ? "../dist/logo-dark.svg" : "../dist/logo.svg";
}
mode.onchange = applyMode;
system.onchange = applyMode;
applyMode();

const screens = {
    password: ["Mot de passe", "camille@example.org", "Votre mot de passe", "••••••••",
        "Se connecter", "Vous avez oublié votre mot de passe ? Utilisez la récupération de compte si elle est proposée."],
    create: ["Créer mon compte", "Indiquez votre adresse email.", "Adresse email", "camille@example.org",
        "Vérifier mon adresse", "Utilisez une adresse à laquelle vous avez accès."],
    done: ["Connexion réussie", "Vous pouvez accéder à Carte Fédé."],
    email: ["Vérifiez vos emails", "Pensez aussi aux courriers indésirables."]
};

function show(name) {
    const [title, context, label, sample, action, hint] = screens[name];
    find("h1").textContent = title;
    find("#context").textContent = context;
    find("#signup").hidden = true;
    find("#back").hidden = false;
    find("details").open = false;
    find("details").hidden = !hint;
    find("#hint").textContent = hint || "";
    for (const [id, text] of Object.entries({field: label, sample, next: action})) {
        find("#" + id).hidden = !text;
        find("#" + id).textContent = text || "";
    }
    find("#next").onclick = () => show(name === "create" ? "email" : "done");
    find("h1").focus();
}

find("#next").onclick = () => show("password");
find("#create").onclick = () => show("create");
find("#back").onclick = () => location.reload();
