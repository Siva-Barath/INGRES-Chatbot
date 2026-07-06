function Message({ text, sender, data }) {
  return (
    <div className={`message ${sender}`}>
      <div className="message-content">
        {text.split('\n').map((line, i) => (
          <p key={i}>{line}</p>
        ))}
      </div>
    </div>
  );
}

export default Message;
