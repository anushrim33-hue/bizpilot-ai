import {api} from './api';
export function uploadDocument(file){const form=new FormData();form.append('file',file);return api('/documents/upload',{method:'POST',body:form})}export const processDocument=id=>api(`/documents/${encodeURIComponent(id)}/process`,{method:'POST'});
