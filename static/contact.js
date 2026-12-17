const form = document.getElementById("contact-form");
const after = document.getElementById("after");
const field = (id) => document.getElementById(id).value.trim();

const topics = { notes: "Comparing notes on AI projects", speaking: "Speaking invitation" };
const topic = topics[new URLSearchParams(window.location.search).get("about")];
if (topic) document.getElementById("subject").value = topic;

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = `${field("message")}\n\n${field("name")}`;
  // Email links need spaces as %20 and line breaks as CRLF.
  const body = text.replace(/\r?\n/g, "\r\n");
  const link = `mailto:${form.dataset.email}?subject=${encodeURIComponent(field("subject"))}&body=${encodeURIComponent(body)}`;

  const note = document.createElement("p");
  note.textContent = `If your email app didn't open, copy the message and send it to ${form.dataset.email}.`;
  const copy = document.createElement("button");
  copy.type = "button";
  copy.className = "button quiet";
  copy.textContent = "Copy message";
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(text);
      copy.textContent = "Message copied";
    } catch {
      copy.textContent = "Couldn't copy. Select the text above instead.";
    }
  });
  after.replaceChildren(note, copy);
  window.location.href = link;
});
