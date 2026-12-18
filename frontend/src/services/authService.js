import {api,setToken} from './api';
export async function login(email,password){const form=new URLSearchParams({username:email,password});let data;try{data=await api('/auth/login',{method:'POST',body:form,headers:{'Content-Type':'application/x-www-form-urlencoded'},auth:false})}catch(e){data=await api('/auth/login',{method:'POST',body:{email,password},auth:false})}if(data.access_token)setToken(data.access_token);return data}
export async function signup(full_name,email,password){const data=await api('/auth/signup',{method:'POST',body:{full_name,email,password},auth:false});if(data.access_token)setToken(data.access_token);return data}
export const me=()=>api('/users/me');export const logout=()=>setToken(null);
