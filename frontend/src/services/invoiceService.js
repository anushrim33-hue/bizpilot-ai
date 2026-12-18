import {api} from './api';
export const getInvoices=()=>api('/invoices/');export const getInvoice=id=>api(`/invoices/${encodeURIComponent(id)}`);export const reviewInvoice=(id,review_status)=>api(`/invoices/${encodeURIComponent(id)}/review`,{method:'PATCH',body:{review_status}});
