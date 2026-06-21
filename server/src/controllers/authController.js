import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';
import User from '../models/User.js';
const tokenFor=u=>jwt.sign({id:u._id,role:u.role},process.env.JWT_SECRET||'development-secret',{expiresIn:process.env.JWT_EXPIRES_IN||'7d'});
export async function register(req,res,next){try{const {name,email,password,role='candidate'}=req.body;if(!name||!email||!password)return res.status(400).json({message:'Name, email, and password are required'});if(password.length<8)return res.status(400).json({message:'Password must be at least 8 characters'});if(await User.exists({email}))return res.status(409).json({message:'Email is already registered'});const user=await User.create({name,email,password:await bcrypt.hash(password,12),role:role==='admin'?'candidate':role});res.status(201).json({token:tokenFor(user),user})}catch(e){next(e)}}
export async function login(req,res,next){try{const user=await User.findOne({email:req.body.email}).select('+password');if(!user||!await bcrypt.compare(req.body.password||'',user.password))return res.status(401).json({message:'Incorrect email or password'});res.json({token:tokenFor(user),user})}catch(e){next(e)}}
