import User from '../models/User.js';
import bcrypt from 'bcryptjs';
import jwt from 'jsonwebtoken';

export const signupUser = async (req, res) => {
    try{
        const {name, email, password} = req.body;
        const userExists = await User.findOne({ email });
        if(userExists){
            return res.status(400).json({
                message: 'User already exists'
            });
        }
        //Hash password
        const hashPassword = await bcrypt.hash(password, 10); 

        //Create user
        await User.create({
            name,
            email,
            password: hashPassword
        });
        res.json({
            message: 'User registered successfully'
        });
    }catch(error){
        res.status(500).json({
            message: 'Server error',
            error: error.message
        });
    }
}

export const loginUser = async (req, res) => {
    try{
        //Check if user already exists
        const {email, password} = req.body;
        const user = await User.findOne({email});
        if(!user){
            return res.status(400).json({
                message: 'User not found'
            });
        }
        //Compare password
        const match = await bcrypt.compare(password, user.password);
        if(!match){
            return res.status(400).json({
                message: 'Invalid credentials'
            });
        }
        //Generate JWT token
        const token = jwt.sign(
            {id: user._id},
            process.env.JWT_SECRET,
            {expiresIn: '1d'}
        );
        res.json({
            message: 'Login successful',
            token,
            user: {
                id: user.id,
                name: user.name,
                email: user.email
            }
        })
    }catch(er){
        res.status(500).json({
            message: 'Server error',
            er
        });
    }
}
