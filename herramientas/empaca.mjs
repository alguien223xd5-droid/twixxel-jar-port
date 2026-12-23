// Pasa los binarios de datos/ a texto base64 dentro de un .json: cargan en cualquier servidor y viajan comprimidos.
// Se corre al final, después de regenerar el mapa o los modelos.
import fs from 'fs';
const D=process.argv[2]||new URL('../datos/',import.meta.url).pathname;
for(const f of fs.readdirSync(D))if(f.endsWith('.bin')){const b=fs.readFileSync(D+f),s=D+f.replace('.bin','.b64.json');fs.writeFileSync(s,JSON.stringify(b.toString('base64')));if(!Buffer.from(JSON.parse(fs.readFileSync(s)),'base64').equals(b))throw new Error('no coincide '+f);fs.unlinkSync(D+f);console.log(f,b.length,'->',fs.statSync(s).size);}
