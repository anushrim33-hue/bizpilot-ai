import React from 'react';export default function DocumentPreview({document}){return <div className="activity-row">{document.file_name||'Document'} · {document.status||'uploaded'}</div>}
